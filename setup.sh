#!/bin/bash

# Setup script for Facial Asymmetry Analysis System

echo "=========================================="
echo "Facial Asymmetry Analysis System Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "Error: Python 3 is not installed or not in PATH"
    exit 1
fi

# Install dependencies
echo ""
echo "Installing required packages..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Setup complete!"
    echo ""
    echo "To run the program:"
    echo "  python3 facial_asymmetry_analyzer.py"
    echo ""
    echo "Optional: Set OPENAI_API_KEY environment variable for AI recommendations"
    echo "  export OPENAI_API_KEY='your-key-here'"
    echo ""
else
    echo ""
    echo "Error: Failed to install dependencies"
    exit 1
fi
