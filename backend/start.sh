#!/bin/bash

# PromptQA Backend Startup Script

echo "🚀 Starting PromptQA Backend..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "⚠️  Dependencies not installed. Installing now..."
    pip install -r requirements.txt
fi

# Create data directory if it doesn't exist
mkdir -p ../data

# Set Python path to include backend directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Run the application
echo "✅ Starting server on http://localhost:8000"
echo "📚 API docs: http://localhost:8000/docs"
echo ""

python main.py
