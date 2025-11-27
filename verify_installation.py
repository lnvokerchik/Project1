#!/usr/bin/env python3
"""
Installation Verification Script
Checks that all components are properly installed and working.
"""

import sys
import os

def check_python_version():
    """Check Python version."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (Need 3.8+)")
        return False

def check_imports():
    """Check required packages."""
    print("\nChecking required packages...")
    packages = {
        'cv2': 'opencv-python',
        'mediapipe': 'mediapipe',
        'numpy': 'numpy'
    }
    
    all_good = True
    for module, package in packages.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'unknown')
            print(f"  ✓ {package} ({version})")
        except ImportError:
            print(f"  ✗ {package} not found")
            all_good = False
    
    return all_good

def check_files():
    """Check that all required files exist."""
    print("\nChecking project files...")
    required_files = [
        'facial_asymmetry_analyzer.py',
        'medical_sources.txt',
        'requirements.txt',
        'README.md',
        'USAGE_GUIDE.md',
        'test_analyzer.py'
    ]
    
    all_good = True
    for filename in required_files:
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            print(f"  ✓ {filename} ({size:,} bytes)")
        else:
            print(f"  ✗ {filename} missing")
            all_good = False
    
    return all_good

def check_camera():
    """Check camera availability."""
    print("\nChecking camera...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret and frame is not None:
                print(f"  ✓ Camera working ({frame.shape[1]}x{frame.shape[0]})")
                return True
            else:
                print("  ⚠ Camera opened but cannot read frame")
                return False
        else:
            print("  ⚠ Camera not accessible (may be in use or need permissions)")
            return False
    except Exception as e:
        print(f"  ⚠ Camera check failed: {e}")
        return False

def check_analyzer():
    """Check that the analyzer can be initialized."""
    print("\nChecking analyzer initialization...")
    try:
        from facial_asymmetry_analyzer import FacialAsymmetryAnalyzer
        analyzer = FacialAsymmetryAnalyzer()
        print("  ✓ Analyzer initialized successfully")
        
        # Test basic functionality
        import numpy as np
        test_score = 7.5
        classification, color = analyzer.classify_asymmetry(test_score)
        print(f"  ✓ Classification working: {test_score}% → {classification}")
        
        return True
    except Exception as e:
        print(f"  ✗ Analyzer initialization failed: {e}")
        return False

def print_summary(results):
    """Print verification summary."""
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    total = len(results)
    passed = sum(results.values())
    
    for check, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {check}")
    
    print("\n" + "-" * 70)
    print(f"  {passed}/{total} checks passed")
    print("-" * 70)
    
    if passed == total:
        print("\n✓ ALL CHECKS PASSED!")
        print("\nYour installation is complete and ready to use.")
        print("\nTo start the analyzer:")
        print("  python3 facial_asymmetry_analyzer.py")
        print("\nFor help:")
        print("  - See README.md for complete documentation")
        print("  - See USAGE_GUIDE.md for detailed instructions")
        print("  - See GET_STARTED.md for quick start guide")
    elif passed >= total - 1 and not results.get('Camera', True):
        print("\n⚠ ALMOST READY!")
        print("\nCamera check failed, but everything else is working.")
        print("This might be because:")
        print("  - Camera is being used by another application")
        print("  - Camera permissions not granted")
        print("  - No camera connected")
        print("\nYou can still run the analyzer - it will prompt for camera access.")
    else:
        print("\n✗ SOME CHECKS FAILED")
        print("\nPlease fix the issues above before running the analyzer.")
        print("\nCommon solutions:")
        print("  - Install missing packages: pip3 install -r requirements.txt")
        print("  - Update Python to 3.8 or higher")
        print("  - Close other applications using the camera")
        print("  - Grant camera permissions to Python")
    
    print("\n" + "=" * 70)
    print("\nIMPORTANT REMINDER:")
    print("This is a screening tool, not a diagnostic device.")
    print("Always consult healthcare professionals for medical concerns.")
    print("=" * 70 + "\n")

def main():
    """Run all verification checks."""
    print("=" * 70)
    print("FACIAL ASYMMETRY ANALYZER - INSTALLATION VERIFICATION")
    print("=" * 70)
    print()
    
    results = {}
    
    # Run all checks
    results['Python Version'] = check_python_version()
    results['Required Packages'] = check_imports()
    results['Project Files'] = check_files()
    results['Analyzer'] = check_analyzer()
    results['Camera'] = check_camera()
    
    # Print summary
    print_summary(results)
    
    # Return exit code
    if all(results.values()):
        sys.exit(0)
    elif sum(results.values()) >= len(results) - 1:
        sys.exit(0)  # Camera failure is non-critical
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
