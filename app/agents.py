import json
from anthropic import Anthropic
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()


class AgentResponse(BaseModel):
    decision: str
    reasoning: str
    score: float
    confidence: float


def get_anthropic_client():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    return Anthropic(api_key=api_key)


def get_model_name():
    return os.getenv("MODEL_NAME", "claude-haiku-4-5-20251001-v1:0")


def extract_response_data(response_text: str) -> dict:
    """Extract and flatten agent response data from potentially nested JSON."""
    json_start = response_text.find('{')
    json_end = response_text.rfind('}') + 1
    json_str = response_text[json_start:json_end]

    try:
        data = json.loads(json_str)

        # Normalize the response data
        result = {
            "decision": "NEUTRAL",
            "reasoning": "Analysis complete",
            "score": 50.0,
            "confidence": 50.0
        }

        # Helper function to find values in nested structures
        def find_value(obj, key):
            if isinstance(obj, dict):
                if key in obj:
                    val = obj[key]
                    # If it's a dict or list, convert to string
                    if isinstance(val, (dict, list)):
                        return json.dumps(val)[:200]
                    return str(val)
                for v in obj.values():
                    found = find_value(v, key)
                    if found:
                        return found
            return None

        # Extract each field, searching nested structures
        if isinstance(data, dict):
            result["decision"] = find_value(data, "decision") or result["decision"]

            reasoning = find_value(data, "reasoning") or find_value(data, "analysis")
            if reasoning:
                result["reasoning"] = reasoning[:500]  # Limit to 500 chars

            score = find_value(data, "score")
            if score:
                try:
                    result["score"] = float(score)
                except (ValueError, TypeError):
                    result["score"] = 50.0

            confidence = find_value(data, "confidence")
            if confidence:
                try:
                    result["confidence"] = float(confidence)
                except (ValueError, TypeError):
                    result["confidence"] = 50.0

        return result

    except (json.JSONDecodeError, ValueError):
        # Fallback if JSON parsing fails
        return {
            "decision": "NEUTRAL",
            "reasoning": response_text[:200],
            "score": 50.0,
            "confidence": 50.0
        }


def applicant_profile_agent(applicant_data: dict) -> AgentResponse:
    """Analyze demographics, income, and employment history."""
    client = get_anthropic_client()

    prompt = f"""Analyze the applicant profile and provide employment stability assessment.

Applicant Information:
- Name: {applicant_data.get('name', 'N/A')}
- Age: {applicant_data.get('age', 'N/A')}
- Employment Status: {applicant_data.get('employment_status', 'N/A')}
- Years Employed: {applicant_data.get('years_employed', 'N/A')}
- Annual Income: ${applicant_data.get('income', 0):,.2f}

Provide your analysis in JSON format with these fields:
- decision: "POSITIVE", "NEUTRAL", or "NEGATIVE"
- reasoning: Brief assessment of employment stability and income reliability
- score: 0-100 scale (100 = excellent profile)
- confidence: 0-100 scale (how confident in this assessment)

Consider:
1. Employment stability (years employed)
2. Age appropriateness for career stage
3. Income level reasonableness
4. Employment status reliability"""

    response = client.messages.create(
        model=get_model_name(),
        max_tokens=1000,
        temperature=0.7,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text
    data = extract_response_data(response_text)
    return AgentResponse(**data)


def financial_risk_agent(financial_data: dict) -> AgentResponse:
    """Evaluate credit score, DTI, and detect financial anomalies."""
    client = get_anthropic_client()

    prompt = f"""Analyze financial risk based on credit metrics and financial stability.

Financial Information:
- Credit Score: {financial_data.get('credit_score', 0)}
- Debt-to-Income Ratio: {financial_data.get('debt_to_income', 0):.2%}
- Existing Debts: ${financial_data.get('existing_debts', 0):,.2f}
- Savings: ${financial_data.get('savings', 0):,.2f}

Provide your analysis in JSON format with these fields:
- decision: "LOW_RISK", "MEDIUM_RISK", or "HIGH_RISK"
- reasoning: Assessment of financial stability and risk factors
- score: 0-100 scale (100 = excellent financial health)
- confidence: 0-100 scale (how confident in this assessment)

Consider:
1. Credit score quality (>700 excellent, 650-700 good, <650 poor)
2. DTI ratio reasonableness (<43% is standard)
3. Savings-to-debt ratio
4. Anomalies in financial patterns"""

    response = client.messages.create(
        model=get_model_name(),
        max_tokens=1000,
        temperature=0.7,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text
    data = extract_response_data(response_text)
    return AgentResponse(**data)


def loan_decision_agent(
    applicant_analysis: AgentResponse,
    financial_analysis: AgentResponse,
    loan_amount: float,
    applicant_income: float
) -> AgentResponse:
    """Synthesize inputs from other agents to make final lending decision."""
    client = get_anthropic_client()

    prompt = f"""Make a final lending decision based on profile and financial risk analysis.

Profile Assessment:
- Decision: {applicant_analysis.decision}
- Score: {applicant_analysis.score}/100
- Confidence: {applicant_analysis.confidence}%
- Details: {applicant_analysis.reasoning}

Financial Risk Assessment:
- Decision: {financial_analysis.decision}
- Score: {financial_analysis.score}/100
- Confidence: {financial_analysis.confidence}%
- Details: {financial_analysis.reasoning}

Loan Parameters:
- Requested Amount: ${loan_amount:,.2f}
- Applicant Income: ${applicant_income:,.2f}
- Loan-to-Income Ratio: {(loan_amount/applicant_income if applicant_income > 0 else 0):.2%}

Provide your final decision in JSON format with these fields:
- decision: "APPROVED", "REJECTED", or "REVIEW_NEEDED"
- reasoning: Comprehensive explanation of the final decision
- score: 0-100 overall risk score (100 = lowest risk)
- confidence: 0-100 scale (how confident in this decision)

Decision criteria:
1. Approve if: profile score >75 AND financial score >80 AND loan-to-income <=50%
2. Reject if: profile score <55 OR financial score <55 OR debt-to-income >50%
3. Review if: any other cases or borderline situations"""

    response = client.messages.create(
        model=get_model_name(),
        max_tokens=1000,
        temperature=0.7,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text
    data = extract_response_data(response_text)
    return AgentResponse(**data)


def compliance_agent(
    applicant_data: dict,
    decision: str,
    final_score: float
) -> AgentResponse:
    """Generate compliance assessment and audit trail entry."""
    client = get_anthropic_client()

    prompt = f"""Generate compliance assessment and audit trail notes for loan decision.

Applicant Summary:
- Name: {applicant_data.get('name', 'N/A')}
- Age: {applicant_data.get('age', 'N/A')}
- Income: ${applicant_data.get('income', 0):,.2f}

Decision: {decision}
Risk Score: {final_score}/100

Provide compliance assessment in JSON format with these fields:
- decision: "COMPLIANT", "CONDITIONAL", or "NON_COMPLIANT"
- reasoning: Compliance notes and regulatory considerations
- score: 0-100 compliance score
- confidence: 0-100 scale (confidence in compliance assessment)

Compliance considerations:
1. Age appropriateness (18-65 standard lending range)
2. Income verification requirements
3. Documentation needed based on risk profile
4. Regulatory compliance (Fair Lending Act, Truth in Lending Act)
5. Fair lending practices"""

    response = client.messages.create(
        model=get_model_name(),
        max_tokens=1000,
        temperature=0.7,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text
    data = extract_response_data(response_text)
    return AgentResponse(**data)
