#!/bin/bash

# Stop the system

echo "Stopping Multi-Agent Loan Approval System..."
echo ""

# Kill FastAPI backend
echo "Stopping backend..."
pkill -f "python -m app.main" || echo "Backend not running"

# Kill Streamlit frontend
echo "Stopping frontend..."
pkill -f "streamlit run" || echo "Frontend not running"

sleep 1

# Verify stopped
if lsof -i :8000 >/dev/null 2>&1; then
    echo "⚠️  Backend still running, forcing kill..."
    lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9 2>/dev/null || true
fi

if lsof -i :8501 >/dev/null 2>&1; then
    echo "⚠️  Frontend still running, forcing kill..."
    lsof -i :8501 | grep LISTEN | awk '{print $2}' | xargs kill -9 2>/dev/null || true
fi

sleep 1

echo ""
echo "✅ System stopped"
echo ""
echo "Verify:"
echo "  lsof -i :8000  (should show nothing)"
echo "  lsof -i :8501  (should show nothing)"
