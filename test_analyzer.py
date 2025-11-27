#!/usr/bin/env python3
"""
Test script for facial asymmetry analyzer.
Tests core functionality without requiring camera access.
"""

import sys
import numpy as np
from facial_asymmetry_analyzer import FacialAsymmetryAnalyzer

def test_initialization():
    """Test that the analyzer can be initialized."""
    print("Testing initialization...")
    try:
        analyzer = FacialAsymmetryAnalyzer()
        print("✓ Analyzer initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return False

def test_distance_calculation():
    """Test distance calculation method."""
    print("\nTesting distance calculation...")
    try:
        analyzer = FacialAsymmetryAnalyzer()
        point1 = np.array([0, 0])
        point2 = np.array([3, 4])
        distance = analyzer.calculate_distance(point1, point2)
        expected = 5.0
        assert abs(distance - expected) < 0.01, f"Expected {expected}, got {distance}"
        print(f"✓ Distance calculation correct: {distance}")
        return True
    except Exception as e:
        print(f"✗ Distance calculation failed: {e}")
        return False

def test_asymmetry_classification():
    """Test asymmetry classification."""
    print("\nTesting asymmetry classification...")
    try:
        analyzer = FacialAsymmetryAnalyzer()
        
        test_cases = [
            (3.0, "Normal", "green"),
            (7.0, "Mild Asymmetry", "yellow"),
            (12.0, "Moderate Asymmetry", "orange"),
            (18.0, "Significant Asymmetry", "red")
        ]
        
        for score, expected_class, expected_color in test_cases:
            classification, color = analyzer.classify_asymmetry(score)
            assert classification == expected_class, f"Score {score}: Expected {expected_class}, got {classification}"
            assert color == expected_color, f"Score {score}: Expected {expected_color}, got {color}"
            print(f"  ✓ Score {score}% → {classification} ({color})")
        
        print("✓ All classification tests passed")
        return True
    except Exception as e:
        print(f"✗ Classification test failed: {e}")
        return False

def test_recommendation_generation():
    """Test recommendation generation."""
    print("\nTesting recommendation generation...")
    try:
        analyzer = FacialAsymmetryAnalyzer()
        
        # Test normal case
        asymmetry_scores = {'eyes': 3.0, 'mouth': 4.0}
        recommendations, urgency = analyzer.generate_recommendations(3.5, asymmetry_scores, "Normal")
        assert urgency == "low", f"Expected 'low' urgency, got {urgency}"
        assert len(recommendations) > 0, "No recommendations generated"
        print("  ✓ Normal asymmetry recommendations generated")
        
        # Test moderate case
        asymmetry_scores = {'eyes': 12.0, 'mouth': 13.0}
        recommendations, urgency = analyzer.generate_recommendations(12.5, asymmetry_scores, "Moderate Asymmetry")
        assert urgency == "moderate", f"Expected 'moderate' urgency, got {urgency}"
        print("  ✓ Moderate asymmetry recommendations generated")
        
        # Test high case
        asymmetry_scores = {'eyes': 18.0, 'mouth': 20.0}
        recommendations, urgency = analyzer.generate_recommendations(19.0, asymmetry_scores, "Significant Asymmetry")
        assert urgency == "high", f"Expected 'high' urgency, got {urgency}"
        print("  ✓ Significant asymmetry recommendations generated")
        
        print("✓ All recommendation tests passed")
        return True
    except Exception as e:
        print(f"✗ Recommendation test failed: {e}")
        return False

def test_condition_detection():
    """Test potential condition detection."""
    print("\nTesting condition detection...")
    try:
        analyzer = FacialAsymmetryAnalyzer()
        
        # Test with high asymmetry
        asymmetry_scores = {'eyes': 15.0, 'mouth': 18.0, 'jaw': 8.0}
        measurements = {}
        conditions = analyzer.detect_potential_conditions(asymmetry_scores, measurements)
        
        assert len(conditions) > 0, "No conditions detected for high asymmetry"
        print(f"  ✓ Detected {len(conditions)} potential condition(s)")
        
        for condition in conditions:
            print(f"    - {condition['condition']}")
        
        print("✓ Condition detection test passed")
        return True
    except Exception as e:
        print(f"✗ Condition detection failed: {e}")
        return False

def test_overall_asymmetry_calculation():
    """Test overall asymmetry calculation."""
    print("\nTesting overall asymmetry calculation...")
    try:
        analyzer = FacialAsymmetryAnalyzer()
        
        asymmetry_scores = {
            'eyes': 10.0,
            'eye_inner': 8.0,
            'mouth': 12.0,
            'eyebrows_inner': 6.0,
            'eyebrows_outer': 4.0,
            'cheeks': 5.0,
            'jaw': 3.0
        }
        
        overall = analyzer.calculate_overall_asymmetry(asymmetry_scores)
        assert 0 <= overall <= 100, f"Overall score out of range: {overall}"
        print(f"  ✓ Overall asymmetry calculated: {overall:.2f}%")
        
        # Test with empty scores
        overall_empty = analyzer.calculate_overall_asymmetry({})
        assert overall_empty == 0, "Empty scores should return 0"
        print("  ✓ Empty scores handled correctly")
        
        print("✓ Overall asymmetry calculation test passed")
        return True
    except Exception as e:
        print(f"✗ Overall asymmetry calculation failed: {e}")
        return False

def test_imports():
    """Test that all required imports are available."""
    print("\nTesting imports...")
    try:
        import cv2
        print(f"  ✓ OpenCV version: {cv2.__version__}")
        
        import mediapipe as mp
        print(f"  ✓ MediaPipe version: {mp.__version__}")
        
        import numpy as np
        print(f"  ✓ NumPy version: {np.__version__}")
        
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 70)
    print("FACIAL ASYMMETRY ANALYZER - TEST SUITE")
    print("=" * 70)
    
    tests = [
        test_imports,
        test_initialization,
        test_distance_calculation,
        test_asymmetry_classification,
        test_recommendation_generation,
        test_condition_detection,
        test_overall_asymmetry_calculation
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 70)
    print("TEST RESULTS")
    print("=" * 70)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\nPassed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n✓ ALL TESTS PASSED!")
        print("\nThe facial asymmetry analyzer is ready to use.")
        print("Run: python facial_asymmetry_analyzer.py")
    else:
        print("\n✗ SOME TESTS FAILED")
        print("Please check the error messages above.")
        sys.exit(1)
    
    print("=" * 70)

if __name__ == "__main__":
    main()
