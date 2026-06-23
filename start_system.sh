#!/bin/bash

# Multi-Agent Loan Approval System - Start Script
# This script starts both backend and frontend in the background

set -e

PROJECT_DIR="/home/ubuntu/Documents/Loan_Application"
cd "$PROJECT_DIR"

echo "════════════════════════════════════════════════════════════════"
echo "Starting Multi-Agent Loan Approval System..."
echo "════════════════════════════════════════════════════════════════"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please run: nano .env and add your ANTHROPIC_API_KEY"
    exit 1
fi

# Check API key is set
API_KEY=$(grep ANTHROPIC_API_KEY .env | cut -d'=' -f2)
if [ -z "$API_KEY" ] || [ "$API_KEY" = "your_api_key_here" ]; then
    echo "❌ ANTHROPIC_API_KEY not properly set in .env!"
    exit 1
fi

echo "✅ Configuration verified"
echo ""

# Kill any existing processes on ports 8000 and 8501
echo "Cleaning up old processes..."
pkill -f "python -m app.main" 2>/dev/null || true
pkill -f "streamlit run" 2>/dev/null || true
sleep 1

# Start FastAPI backend
echo "🚀 Starting FastAPI backend on port 8000..."
nohup python -m app.main > backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Wait for backend to start
sleep 3

# Check if backend started successfully
if ! lsof -i :8000 >/dev/null 2>&1; then
    echo "❌ Backend failed to start. Check backend.log:"
    tail -20 backend.log
    exit 1
fi

echo "✅ Backend running on http://0.0.0.0:8000"
echo ""

# Start Streamlit frontend
echo "🚀 Starting Streamlit frontend on port 8501..."
nohup streamlit run ui/streamlit_app.py --server.port=8501 > frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait for frontend to start
sleep 3

# Check if frontend started successfully
if ! lsof -i :8501 >/dev/null 2>&1; then
    echo "❌ Frontend failed to start. Check frontend.log:"
    tail -20 frontend.log
    exit 1
fi

echo "✅ Frontend running on http://localhost:8501"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "✅ SYSTEM STARTED SUCCESSFULLY!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📖 API Documentation:"
echo "   http://localhost:8000/docs"
echo ""
echo "🌐 Web Interface:"
echo "   http://localhost:8501"
echo ""
echo "📊 View Logs:"
echo "   Backend:  tail -f backend.log"
echo "   Frontend: tail -f frontend.log"
echo ""
echo "🛑 Stop System:"
echo "   bash stop_system.sh"
echo ""
echo "════════════════════════════════════════════════════════════════"
