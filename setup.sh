#!/bin/bash

# Simple development setup script

echo "🚀 Nonprofit Backend - Development Setup"
echo "========================================"
echo ""

# Check Python version
echo "✓ Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "  Python version: $python_version"
echo ""

# Create virtual environment
echo "✓ Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate
echo ""

# Install dependencies
echo "✓ Installing dependencies..."
pip install -r requirements.txt
pip install -r requirements-dev.txt
echo ""

# Create .env file
if [ ! -f ".env" ]; then
    echo "✓ Creating .env file..."
    cp .env.example .env
    echo "  ⚠️  Please update .env with your credentials:"
    echo "     - SUPABASE_URL"
    echo "     - SUPABASE_KEY"
    echo "     - RESEND_API_KEY"
    echo ""
fi

# Format code
echo "✓ Formatting code..."
black *.py
echo ""

# Run linter
echo "✓ Running linter..."
ruff check .
echo ""

# Run tests
echo "✓ Running tests..."
pytest -v
echo ""

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env with your Supabase and Resend credentials"
echo "2. Set up the database table (see README.md)"
echo "3. Run: uvicorn main:app --reload"
echo ""
