#!/bin/bash
# Simple launcher script for facial asymmetry detector

echo "===================================================="
echo "  Facial Asymmetry Detection System"
echo "===================================================="
echo ""
echo "Checking dependencies..."

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed"
    exit 1
fi

# Check if required packages are installed
python3 -c "import cv2, mediapipe, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing required packages..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install dependencies"
        exit 1
    fi
fi

echo "Dependencies OK!"
echo ""
echo "Starting facial asymmetry detector..."
echo ""

# Run the program
python3 facial_asymmetry_detector.py

echo ""
echo "Facial asymmetry detector stopped."
