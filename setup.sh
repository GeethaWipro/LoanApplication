#!/bin/bash

# Multi-Agent Loan Approval System - Setup Script

set -e

echo "=========================================="
echo "Multi-Agent Loan Approval System Setup"
echo "=========================================="
echo ""

# Check Python version
echo "✓ Checking Python version..."
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "  Python version: $PYTHON_VERSION"

# Create virtual environment
echo ""
echo "✓ Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo ""
echo "✓ Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

# Install dependencies
echo ""
echo "✓ Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

# Create .env if not exists
echo ""
echo "✓ Setting up environment configuration..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "  Created .env - UPDATE WITH YOUR API KEY!"
else
    echo "  .env already exists"
fi

# Initialize database
echo ""
echo "✓ Initializing database..."
python3 -c "from app.models import init_db; init_db(); print('  Database initialized')"

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Update .env with your ANTHROPIC_API_KEY:"
echo "   nano .env"
echo ""
echo "2. Start the backend (Terminal 1):"
echo "   python -m app.main"
echo ""
echo "3. Start the frontend (Terminal 2):"
echo "   streamlit run ui/streamlit_app.py --server.port=8501"
echo ""
echo "4. Open browser to:"
echo "   http://localhost:8501"
echo ""
echo "For more details, see docs/QUICKSTART.md"
echo ""
