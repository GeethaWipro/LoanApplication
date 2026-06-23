import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Loan Approval System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

# Styling
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .decision-approved {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.25rem;
    }
    .decision-rejected {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        border-radius: 0.25rem;
    }
    .decision-review {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)


def format_decision_display(decision: str) -> tuple:
    """Format decision with appropriate styling and emoji."""
    if decision == "APPROVED":
        return "✅ APPROVED", "decision-approved"
    elif decision == "REJECTED":
        return "❌ REJECTED", "decision-rejected"
    else:
        return "⚠️ REVIEW NEEDED", "decision-review"


def submit_application(form_data: dict) -> dict:
    """Submit loan application to API."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/applications",
            json=form_data,
            timeout=30
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"API Error: {response.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_application(app_id: int) -> dict:
    """Retrieve application details."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/applications/{app_id}",
            timeout=10
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"Application not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_applications(skip: int = 0, limit: int = 20) -> dict:
    """Get list of applications."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/applications",
            params={"skip": skip, "limit": limit},
            timeout=10
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"Failed to retrieve applications"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# Main navigation
st.title("💰 Multi-Agent Loan Approval System")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["Submit Application", "View Applications", "Application Details"])

# Tab 1: Submit Application
with tab1:
    st.header("Submit New Loan Application")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Applicant Information")
        name = st.text_input("Full Name")
        age = st.number_input("Age", min_value=18, max_value=120, value=35)
        employment_status = st.selectbox(
            "Employment Status",
            ["Employed Full-time", "Employed Part-time", "Self-employed", "Unemployed", "Retired"]
        )
        years_employed = st.number_input("Years of Employment", min_value=0.0, value=5.0, step=0.5)
        income = st.number_input("Annual Income ($)", min_value=0.0, value=50000.0, step=1000.0)

    with col2:
        st.subheader("Financial Information")
        credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=700)
        existing_debts = st.number_input("Existing Debts ($)", min_value=0.0, value=10000.0, step=1000.0)
        savings = st.number_input("Savings ($)", min_value=0.0, value=25000.0, step=1000.0)
        loan_amount = st.number_input("Requested Loan Amount ($)", min_value=1000.0, value=100000.0, step=1000.0)

    # Calculate DTI
    if income > 0:
        monthly_income = income / 12
        monthly_debt = existing_debts / 12 if existing_debts > 0 else 0
        monthly_loan = loan_amount / 360  # 30-year standard
        dti = (monthly_debt + monthly_loan) / monthly_income
    else:
        dti = 0.0

    st.metric("Estimated Debt-to-Income Ratio", f"{dti:.1%}", delta="Standard limit is 43%")

    if st.button("🚀 Submit Application", use_container_width=True, key="submit_btn"):
        # Validation
        if not name or not employment_status:
            st.error("Please fill in all required fields")
        else:
            with st.spinner("Processing application..."):
                form_data = {
                    "name": name,
                    "age": age,
                    "employment_status": employment_status,
                    "years_employed": years_employed,
                    "income": income,
                    "credit_score": credit_score,
                    "debt_to_income": dti,
                    "existing_debts": existing_debts,
                    "savings": savings,
                    "loan_amount": loan_amount
                }

                result = submit_application(form_data)

                if result["success"]:
                    st.success("✅ Application submitted successfully!")
                    data = result["data"]

                    # Display results
                    st.markdown("---")
                    st.subheader("Decision Results")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        decision_text, decision_class = format_decision_display(data["decision"])
                        st.markdown(f"<div class='{decision_class}'><strong>{decision_text}</strong></div>",
                                  unsafe_allow_html=True)

                    with col2:
                        risk_score = data.get('risk_score')
                        if risk_score is not None:
                            st.metric("Risk Score", f"{risk_score:.0f}/100")
                        else:
                            st.metric("Risk Score", "N/A")

                    with col3:
                        confidence = data.get('confidence')
                        if confidence is not None:
                            st.metric("Confidence", f"{confidence:.0f}%")
                        else:
                            st.metric("Confidence", "N/A")

                    # Decision reasoning
                    if data.get("decision_reasoning"):
                        st.markdown("### Decision Reasoning")
                        st.info(data["decision_reasoning"])

                    # Audit trail
                    st.markdown("### Agent Analysis Audit Trail")
                    for log in data.get("audit_logs", []):
                        score = log.get('score')
                        score_str = f"{score:.0f}/100" if score is not None else "N/A"
                        with st.expander(f"🤖 {log['agent_name']} - Score: {score_str}"):
                            st.write(f"**Analysis:** {log['analysis']}")
                            col1, col2 = st.columns(2)
                            with col1:
                                if score is not None:
                                    st.metric("Score", f"{score:.0f}/100")
                                else:
                                    st.metric("Score", "N/A")
                            with col2:
                                confidence = log.get('confidence')
                                if confidence is not None:
                                    st.metric("Confidence", f"{confidence:.0f}%")
                                else:
                                    st.metric("Confidence", "N/A")
                            st.caption(f"Generated: {log['created_at']}")

                    # Application ID for reference
                    st.markdown("---")
                    st.info(f"**Application ID:** {data['id']}")

                else:
                    st.error(f"❌ Error: {result['error']}")


# Tab 2: View Applications
with tab2:
    st.header("All Applications")

    # Refresh button
    if st.button("🔄 Refresh Applications", use_container_width=True):
        st.rerun()

    with st.spinner("Loading applications..."):
        result = list_applications(limit=100)

        if result["success"]:
            applications = result["data"]

            if applications:
                # Create table data
                table_data = []
                for app in applications:
                    decision_emoji = "✅" if app["decision"] == "APPROVED" else "❌" if app["decision"] == "REJECTED" else "⚠️"
                    table_data.append({
                        "ID": app["id"],
                        "Name": app["name"],
                        "Decision": f"{decision_emoji} {app['decision']}",
                        "Risk Score": f"{app['risk_score']:.0f}" if app['risk_score'] else "N/A",
                        "Confidence": f"{app['confidence']:.0f}%" if app['confidence'] else "N/A",
                        "Submitted": app["created_at"][:10]
                    })

                st.dataframe(
                    table_data,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "ID": st.column_config.NumberColumn(width="small"),
                        "Name": st.column_config.TextColumn(width="medium"),
                        "Decision": st.column_config.TextColumn(width="medium"),
                        "Risk Score": st.column_config.TextColumn(width="small"),
                        "Confidence": st.column_config.TextColumn(width="small"),
                        "Submitted": st.column_config.TextColumn(width="small"),
                    }
                )

                # Statistics
                st.markdown("---")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    total = len(applications)
                    st.metric("Total Applications", total)
                with col2:
                    approved = sum(1 for app in applications if app["decision"] == "APPROVED")
                    st.metric("Approved", approved, f"{100*approved/total:.0f}%" if total > 0 else "0%")
                with col3:
                    rejected = sum(1 for app in applications if app["decision"] == "REJECTED")
                    st.metric("Rejected", rejected, f"{100*rejected/total:.0f}%" if total > 0 else "0%")
                with col4:
                    review = sum(1 for app in applications if app["decision"] == "REVIEW_NEEDED")
                    st.metric("Review Needed", review, f"{100*review/total:.0f}%" if total > 0 else "0%")

            else:
                st.info("No applications submitted yet")
        else:
            st.error(f"Error loading applications: {result['error']}")


# Tab 3: Application Details
with tab3:
    st.header("Application Details Lookup")

    app_id = st.number_input("Enter Application ID", min_value=1, step=1)

    if st.button("🔍 Search", use_container_width=True):
        with st.spinner("Retrieving application..."):
            result = get_application(int(app_id))

            if result["success"]:
                app = result["data"]

                # Header
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"### {app['name']}")
                with col2:
                    decision_text, decision_class = format_decision_display(app["decision"])
                    st.markdown(f"<div class='{decision_class}'>{decision_text}</div>",
                              unsafe_allow_html=True)
                with col3:
                    st.metric("Application ID", app['id'])

                st.markdown("---")

                # Application Details
                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("Applicant Profile")
                    st.write(f"**Age:** {app['age']}")
                    st.write(f"**Employment:** {app['employment_status']}")
                    st.write(f"**Years Employed:** {app['years_employed']}")
                    st.write(f"**Annual Income:** ${app['income']:,.2f}")

                with col2:
                    st.subheader("Financial Profile")
                    st.write(f"**Credit Score:** {app['credit_score']}")
                    st.write(f"**DTI Ratio:** {app['debt_to_income']:.1%}")
                    st.write(f"**Existing Debts:** ${app['existing_debts']:,.2f}")
                    st.write(f"**Savings:** ${app['savings']:,.2f}")

                # Decision metrics
                st.markdown("---")
                st.subheader("Decision Metrics")
                col1, col2, col3 = st.columns(3)
                with col1:
                    risk_score = app.get('risk_score')
                    if risk_score is not None:
                        st.metric("Risk Score", f"{risk_score:.0f}/100")
                    else:
                        st.metric("Risk Score", "N/A")
                with col2:
                    confidence = app.get('confidence')
                    if confidence is not None:
                        st.metric("Confidence Level", f"{confidence:.0f}%")
                    else:
                        st.metric("Confidence Level", "N/A")
                with col3:
                    avg_confidence = app.get('confidence') if app.get('confidence') else 0
                    st.metric("Assessment Quality", "High" if avg_confidence > 80 else "Medium" if avg_confidence > 60 else "Low")

                # Decision reasoning
                if app.get("decision_reasoning"):
                    st.markdown("---")
                    st.subheader("Decision Reasoning")
                    st.info(app["decision_reasoning"])

                # Audit trail
                st.markdown("---")
                st.subheader("Complete Audit Trail")

                for log in app.get("audit_logs", []):
                    confidence = log.get('confidence')
                    confidence_str = f"{confidence:.0f}%" if confidence is not None else "N/A"
                    with st.expander(f"🤖 **{log['agent_name']}** - Confidence: {confidence_str}", expanded=False):
                        st.write(f"**Analysis:**\n{log['analysis']}")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            score = log.get('score')
                            if score is not None:
                                st.metric("Score", f"{score:.0f}/100")
                            else:
                                st.metric("Score", "N/A")
                        with col2:
                            if confidence is not None:
                                st.metric("Confidence", f"{confidence:.0f}%")
                            else:
                                st.metric("Confidence", "N/A")
                        with col3:
                            st.caption(f"Timestamp: {log['created_at']}")

            else:
                st.error(f"Application not found: {result['error']}")


# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888;'>
    <small>Multi-Agent Loan Approval System | Powered by Claude Haiku 4.5</small>
</div>
""", unsafe_allow_html=True)
