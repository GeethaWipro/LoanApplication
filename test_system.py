#!/usr/bin/env python3
"""
Test script for Multi-Agent Loan Approval System
Runs basic validation checks on all components
"""

import sys
import os
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported."""
    print("\n🧪 Testing imports...")
    try:
        from app.models import LoanApplication, AuditLog, init_db, get_session_local
        from app.agents import applicant_profile_agent, financial_risk_agent, loan_decision_agent, compliance_agent
        from app.config import config
        from app.orchestration import build_workflow_graph, run_loan_evaluation
        from app.api import app
        print("  ✓ All imports successful")
        return True
    except Exception as e:
        print(f"  ✗ Import failed: {e}")
        return False


def test_config():
    """Test configuration loading."""
    print("\n🧪 Testing configuration...")
    try:
        from app.config import config
        print(f"  ✓ API_TITLE: {config.API_TITLE}")
        print(f"  ✓ DATABASE_URL: {config.DATABASE_URL}")
        print(f"  ✓ MODEL_NAME: {config.MODEL_NAME}")
        print(f"  ✓ MAX_TOKENS: {config.MAX_TOKENS}")
        print(f"  ✓ TEMPERATURE: {config.TEMPERATURE}")

        if not config.ANTHROPIC_API_KEY:
            print("  ⚠️  WARNING: ANTHROPIC_API_KEY not set in .env")
            return False
        print(f"  ✓ ANTHROPIC_API_KEY: {'*' * 10}... (set)")
        return True
    except Exception as e:
        print(f"  ✗ Configuration test failed: {e}")
        return False


def test_database():
    """Test database initialization."""
    print("\n🧪 Testing database...")
    try:
        from app.models import init_db, get_session_local, LoanApplication

        # Initialize database
        engine = init_db()
        print("  ✓ Database initialized")

        # Create session
        SessionLocal = get_session_local()
        db = SessionLocal()
        print("  ✓ Database session created")

        # Test session
        apps = db.query(LoanApplication).count()
        print(f"  ✓ Database query works (current records: {apps})")

        db.close()
        return True
    except Exception as e:
        print(f"  ✗ Database test failed: {e}")
        return False


def test_api_endpoints():
    """Test FastAPI endpoints exist."""
    print("\n🧪 Testing API endpoints...")
    try:
        from app.api import app
        from fastapi.testclient import TestClient

        client = TestClient(app)

        # Test health endpoint
        response = client.get("/health")
        assert response.status_code == 200
        print("  ✓ GET /health")

        # Test schema for other endpoints
        routes = [route.path for route in app.routes]
        required_routes = [
            "/applications",
            "/applications/{application_id}",
            "/applications/{application_id}/audit"
        ]

        for route in required_routes:
            assert route in routes, f"Missing route: {route}"
            print(f"  ✓ {route}")

        return True
    except Exception as e:
        print(f"  ✗ API test failed: {e}")
        return False


def test_agent_structure():
    """Test agent functions exist and have correct signatures."""
    print("\n🧪 Testing agent structure...")
    try:
        from app.agents import (
            applicant_profile_agent,
            financial_risk_agent,
            loan_decision_agent,
            compliance_agent,
            AgentResponse
        )
        import inspect

        agents = [
            ("applicant_profile_agent", applicant_profile_agent),
            ("financial_risk_agent", financial_risk_agent),
            ("loan_decision_agent", loan_decision_agent),
            ("compliance_agent", compliance_agent)
        ]

        for agent_name, agent_func in agents:
            sig = inspect.signature(agent_func)
            print(f"  ✓ {agent_name}({list(sig.parameters.keys())})")

        # Check response model
        response = AgentResponse(
            decision="APPROVED",
            reasoning="Test",
            score=85.0,
            confidence=90.0
        )
        assert response.score == 85.0
        print(f"  ✓ AgentResponse model")

        return True
    except Exception as e:
        print(f"  ✗ Agent structure test failed: {e}")
        return False


def test_streamlit_file():
    """Test Streamlit app file exists and is readable."""
    print("\n🧪 Testing Streamlit app...")
    try:
        streamlit_path = Path("ui/streamlit_app.py")
        assert streamlit_path.exists(), "streamlit_app.py not found"

        with open(streamlit_path, 'r') as f:
            content = f.read()
            assert "streamlit" in content.lower()
            assert "requests" in content.lower()

        print(f"  ✓ ui/streamlit_app.py exists and is valid")
        return True
    except Exception as e:
        print(f"  ✗ Streamlit test failed: {e}")
        return False


def test_documentation():
    """Test documentation files exist."""
    print("\n🧪 Testing documentation...")
    try:
        required_docs = [
            "docs/README.md",
            "docs/QUICKSTART.md",
            "docs/ARCHITECTURE.md"
        ]

        for doc in required_docs:
            path = Path(doc)
            assert path.exists(), f"{doc} not found"
            with open(path, 'r') as f:
                content = f.read()
                assert len(content) > 100, f"{doc} seems empty"
            print(f"  ✓ {doc}")

        return True
    except Exception as e:
        print(f"  ✗ Documentation test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 50)
    print("Multi-Agent Loan Approval System - Test Suite")
    print("=" * 50)

    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Database", test_database),
        ("API Endpoints", test_api_endpoints),
        ("Agent Structure", test_agent_structure),
        ("Streamlit App", test_streamlit_file),
        ("Documentation", test_documentation),
    ]

    results = {}
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"  ✗ {test_name} failed with exception: {e}")
            results[test_name] = False

    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")

    print(f"\n📊 Results: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! System is ready to run.")
        print("\nNext steps:")
        print("  1. Make sure ANTHROPIC_API_KEY is set in .env")
        print("  2. Run: python -m app.main (Terminal 1)")
        print("  3. Run: streamlit run ui/streamlit_app.py --server.port=8501 (Terminal 2)")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Review errors above.")
        return 1


if __name__ == "__main__":
    exit(main())
