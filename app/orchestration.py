from typing import Optional
from app.agents import (
    applicant_profile_agent,
    financial_risk_agent,
    loan_decision_agent,
    compliance_agent,
    AgentResponse
)
from sqlalchemy.orm import Session
from app.models import AuditLog, LoanApplication


def run_loan_evaluation(
    application_id: int,
    applicant_data: dict,
    financial_data: dict,
    db: Session
) -> dict:
    """Execute the full loan evaluation workflow sequentially."""

    profile_analysis: Optional[AgentResponse] = None
    risk_analysis: Optional[AgentResponse] = None
    final_decision: Optional[AgentResponse] = None
    compliance_assessment: Optional[AgentResponse] = None
    error: Optional[str] = None

    try:
        # Step 1: Profile Analysis
        profile_analysis = applicant_profile_agent(applicant_data)
        audit_log = AuditLog(
            application_id=application_id,
            agent_name="Applicant Profile Agent",
            analysis=profile_analysis.reasoning,
            score=profile_analysis.score,
            confidence=profile_analysis.confidence
        )
        db.add(audit_log)
        db.commit()

        # Step 2: Financial Risk Analysis
        risk_analysis = financial_risk_agent(financial_data)
        audit_log = AuditLog(
            application_id=application_id,
            agent_name="Financial Risk Agent",
            analysis=risk_analysis.reasoning,
            score=risk_analysis.score,
            confidence=risk_analysis.confidence
        )
        db.add(audit_log)
        db.commit()

        # Step 3: Loan Decision
        if not profile_analysis or not risk_analysis:
            error = "Missing required analyses"
        else:
            loan_amount = financial_data.get("loan_amount", 0)
            applicant_income = applicant_data.get("income", 0)

            final_decision = loan_decision_agent(
                profile_analysis,
                risk_analysis,
                loan_amount,
                applicant_income
            )
            audit_log = AuditLog(
                application_id=application_id,
                agent_name="Loan Decision Agent",
                analysis=final_decision.reasoning,
                score=final_decision.score,
                confidence=final_decision.confidence
            )
            db.add(audit_log)
            db.commit()

        # Step 4: Compliance Assessment
        if final_decision:
            compliance_assessment = compliance_agent(
                applicant_data,
                final_decision.decision,
                final_decision.score
            )
            audit_log = AuditLog(
                application_id=application_id,
                agent_name="Compliance Agent",
                analysis=compliance_assessment.reasoning,
                score=compliance_assessment.score,
                confidence=compliance_assessment.confidence
            )
            db.add(audit_log)
            db.commit()

            # Update application with final decision
            app = db.query(LoanApplication).filter(
                LoanApplication.id == application_id
            ).first()
            if app:
                app.decision = final_decision.decision
                app.risk_score = final_decision.score
                app.confidence = final_decision.confidence
                app.decision_reasoning = final_decision.reasoning
                db.commit()

    except Exception as e:
        error = f"Workflow error: {str(e)}"

    return {
        "application_id": application_id,
        "profile_analysis": profile_analysis,
        "risk_analysis": risk_analysis,
        "final_decision": final_decision,
        "compliance_assessment": compliance_assessment,
        "error": error
    }
