from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import logging
from datetime import datetime

from app.models import (
    LoanApplication,
    AuditLog,
    get_session_local,
    init_db,
    DecisionEnum
)
from app.orchestration import run_loan_evaluation
from pydantic import BaseModel

logger = logging.getLogger(__name__)

# Initialize database
init_db()

app = FastAPI(
    title="Loan Approval System",
    description="Multi-Agent Loan Evaluation API",
    version="1.0.0"
)


# Pydantic models for API
class ApplicationRequest(BaseModel):
    name: str
    age: int
    employment_status: str
    years_employed: float
    income: float
    credit_score: int
    debt_to_income: float
    existing_debts: float
    savings: float
    loan_amount: float = 0.0


class AuditLogResponse(BaseModel):
    id: int
    agent_name: str
    analysis: str
    score: float | None
    confidence: float | None
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationResponse(BaseModel):
    id: int
    name: str
    decision: str
    risk_score: float | None
    confidence: float | None
    decision_reasoning: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ApplicationDetailResponse(ApplicationResponse):
    age: int
    employment_status: str
    years_employed: float
    income: float
    credit_score: int
    debt_to_income: float
    existing_debts: float
    savings: float
    audit_logs: List[AuditLogResponse]

    class Config:
        from_attributes = True


def get_db():
    SessionLocal = get_session_local()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Loan Approval System"}


@app.post("/applications", response_model=ApplicationDetailResponse)
def submit_application(
    request: ApplicationRequest,
    db: Session = Depends(get_db)
):
    """Submit a new loan application for evaluation."""
    try:
        # Create application record
        db_application = LoanApplication(
            name=request.name,
            age=request.age,
            employment_status=request.employment_status,
            years_employed=request.years_employed,
            income=request.income,
            credit_score=request.credit_score,
            debt_to_income=request.debt_to_income,
            existing_debts=request.existing_debts,
            savings=request.savings,
            decision=DecisionEnum.REVIEW_NEEDED
        )
        db.add(db_application)
        db.commit()
        db.refresh(db_application)

        # Prepare data for evaluation
        applicant_data = {
            "name": request.name,
            "age": request.age,
            "employment_status": request.employment_status,
            "years_employed": request.years_employed,
            "income": request.income
        }

        financial_data = {
            "credit_score": request.credit_score,
            "debt_to_income": request.debt_to_income,
            "existing_debts": request.existing_debts,
            "savings": request.savings,
            "loan_amount": request.loan_amount
        }

        # Run evaluation workflow
        result = run_loan_evaluation(
            db_application.id,
            applicant_data,
            financial_data,
            db
        )

        if result["error"]:
            logger.error(f"Evaluation error: {result['error']}")
            db_application.decision = DecisionEnum.REVIEW_NEEDED
        else:
            db_application.decision = result["final_decision"].decision
            db_application.risk_score = result["final_decision"].score
            db_application.confidence = result["final_decision"].confidence
            db_application.decision_reasoning = result["final_decision"].reasoning

        db.commit()
        db.refresh(db_application)

        # Fetch audit logs
        audit_logs = db.query(AuditLog).filter(
            AuditLog.application_id == db_application.id
        ).all()

        return ApplicationDetailResponse(
            id=db_application.id,
            name=db_application.name,
            age=db_application.age,
            employment_status=db_application.employment_status,
            years_employed=db_application.years_employed,
            income=db_application.income,
            credit_score=db_application.credit_score,
            debt_to_income=db_application.debt_to_income,
            existing_debts=db_application.existing_debts,
            savings=db_application.savings,
            decision=db_application.decision,
            risk_score=db_application.risk_score,
            confidence=db_application.confidence,
            decision_reasoning=db_application.decision_reasoning,
            created_at=db_application.created_at,
            updated_at=db_application.updated_at,
            audit_logs=[AuditLogResponse.from_orm(log) for log in audit_logs]
        )

    except Exception as e:
        logger.error(f"Application submission error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/applications/{application_id}", response_model=ApplicationDetailResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve a specific loan application and its decision."""
    db_application = db.query(LoanApplication).filter(
        LoanApplication.id == application_id
    ).first()

    if not db_application:
        raise HTTPException(status_code=404, detail="Application not found")

    audit_logs = db.query(AuditLog).filter(
        AuditLog.application_id == application_id
    ).all()

    return ApplicationDetailResponse(
        id=db_application.id,
        name=db_application.name,
        age=db_application.age,
        employment_status=db_application.employment_status,
        years_employed=db_application.years_employed,
        income=db_application.income,
        credit_score=db_application.credit_score,
        debt_to_income=db_application.debt_to_income,
        existing_debts=db_application.existing_debts,
        savings=db_application.savings,
        decision=db_application.decision,
        risk_score=db_application.risk_score,
        confidence=db_application.confidence,
        decision_reasoning=db_application.decision_reasoning,
        created_at=db_application.created_at,
        updated_at=db_application.updated_at,
        audit_logs=[AuditLogResponse.from_orm(log) for log in audit_logs]
    )


@app.get("/applications", response_model=List[ApplicationResponse])
def list_applications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all loan applications with pagination."""
    applications = db.query(LoanApplication).offset(skip).limit(limit).all()
    return [
        ApplicationResponse(
            id=app.id,
            name=app.name,
            decision=app.decision,
            risk_score=app.risk_score,
            confidence=app.confidence,
            decision_reasoning=app.decision_reasoning,
            created_at=app.created_at,
            updated_at=app.updated_at
        )
        for app in applications
    ]


@app.get("/applications/{application_id}/audit", response_model=List[AuditLogResponse])
def get_audit_trail(
    application_id: int,
    db: Session = Depends(get_db)
):
    """Get complete audit trail for an application."""
    # Verify application exists
    db_application = db.query(LoanApplication).filter(
        LoanApplication.id == application_id
    ).first()

    if not db_application:
        raise HTTPException(status_code=404, detail="Application not found")

    audit_logs = db.query(AuditLog).filter(
        AuditLog.application_id == application_id
    ).order_by(AuditLog.created_at).all()

    return [AuditLogResponse.from_orm(log) for log in audit_logs]
