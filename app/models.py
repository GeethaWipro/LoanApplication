from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

Base = declarative_base()


class DecisionEnum(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    REVIEW_NEEDED = "REVIEW_NEEDED"


class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id = Column(Integer, primary_key=True, index=True)

    # Applicant information
    name = Column(String, index=True)
    age = Column(Integer)
    employment_status = Column(String)
    years_employed = Column(Float)
    income = Column(Float)

    # Financial information
    credit_score = Column(Integer)
    debt_to_income = Column(Float)
    existing_debts = Column(Float)
    savings = Column(Float)

    # Decision information
    decision = Column(String, default=DecisionEnum.REVIEW_NEEDED)
    risk_score = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Decision reasoning
    decision_reasoning = Column(Text, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("loan_applications.id"), index=True)

    agent_name = Column(String)
    analysis = Column(Text)
    score = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


def get_database_url():
    return os.getenv("DATABASE_URL", "sqlite:///./loan_app.db")


def init_db():
    database_url = get_database_url()
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False} if "sqlite" in database_url else {}
    )
    Base.metadata.create_all(bind=engine)
    return engine


def get_session_local():
    database_url = get_database_url()
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False} if "sqlite" in database_url else {}
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal
