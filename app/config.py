import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # API Configuration
    API_TITLE = "Loan Approval System"
    API_VERSION = "1.0.0"
    API_DESCRIPTION = "Multi-Agent Loan Approval System using Claude Haiku 4.5"

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./loan_app.db")

    # Anthropic Configuration
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    MODEL_NAME = os.getenv("MODEL_NAME", "claude-haiku-4-5-20251001")
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

    # Server Configuration
    FASTAPI_PORT = int(os.getenv("FASTAPI_PORT", "8000"))
    STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    # Validation
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")


config = Config()
