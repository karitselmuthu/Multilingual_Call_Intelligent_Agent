#!/bin/bash
# Startup script for Multilingual Call Intelligent Agent

set -e

echo "🚀 Multilingual Call Intelligent Agent"
echo "======================================="

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✅ .env created. Please edit it with your API keys:"
        echo "   - SPEECHMATICS_API_KEY"
        echo "   - GOOGLE_API_KEY"
        exit 1
    else
        echo "❌ .env.example not found!"
        exit 1
    fi
fi

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✅ Python $python_version (required: $required_version+)"
else
    echo "❌ Python $python_version is too old. Required: $required_version+"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🔄 Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate

echo "📥 Installing/updating dependencies..."
pip install -q -r requirements.txt

echo ""
echo "✅ All checks passed!"
echo ""
echo "🌐 Starting Multilingual Call Intelligent Agent..."
echo "📱 Access the UI at: http://localhost:7860"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
