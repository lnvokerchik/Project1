#!/bin/bash
# Quick installation and run script for Facial Asymmetry Analyzer

echo "======================================================================="
echo "FACIAL ASYMMETRY ANALYZER - INSTALLATION & SETUP"
echo "======================================================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo "✓ Python 3 found: $PYTHON_VERSION"
else
    echo "✗ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo ""
echo "Installing required packages..."
echo "This may take a few minutes..."
echo ""

pip3 install -q opencv-python mediapipe numpy

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

echo ""
echo "Running tests..."
python3 test_analyzer.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ All tests passed!"
    echo ""
    echo "======================================================================="
    echo "INSTALLATION COMPLETE!"
    echo "======================================================================="
    echo ""
    echo "To run the analyzer:"
    echo "  python3 facial_asymmetry_analyzer.py"
    echo ""
    echo "Documentation:"
    echo "  - README.md: Complete documentation"
    echo "  - USAGE_GUIDE.md: Detailed usage instructions"
    echo "  - medical_sources.txt: Medical references"
    echo "  - PROJECT_SUMMARY.md: Project overview"
    echo ""
    echo "IMPORTANT: This is a screening tool, not a diagnostic device."
    echo "Always consult healthcare professionals for medical concerns."
    echo ""
    echo "======================================================================="
    echo ""
    
    read -p "Would you like to start the analyzer now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python3 facial_asymmetry_analyzer.py
    fi
else
    echo ""
    echo "✗ Tests failed. Please check error messages above."
    exit 1
fi
