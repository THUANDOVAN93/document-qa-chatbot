#!/bin/bash

# Quick Start Script for Document Q&A Chatbot
# Run this script to set up the project automatically

echo "=================================="
echo "Document Q&A Chatbot - Quick Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Found $PYTHON_VERSION"
else
    echo "✗ Python 3 not found. Please install Python 3.9+ first."
    echo "  Download from: https://www.python.org/downloads/"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt --quiet
echo "✓ Dependencies installed"

# Check for API key
echo ""
echo "Checking for Anthropic API key..."
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo ""
    echo "⚠ ANTHROPIC_API_KEY not set!"
    echo ""
    echo "To get your API key:"
    echo "1. Go to https://console.anthropic.com/"
    echo "2. Sign up or log in"
    echo "3. Create an API key"
    echo ""
    echo "Then set it with:"
    echo "  export ANTHROPIC_API_KEY='your-api-key-here'"
    echo ""
    echo "After setting the key, run: python app.py"
else
    echo "✓ API key found"
    echo ""
    echo "=================================="
    echo "Setup complete! Starting the app..."
    echo "=================================="
    echo ""
    python app.py
fi