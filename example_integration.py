#!/usr/bin/env python3
"""
Example: Integrating the Facial Asymmetry Analyzer into other applications.

This demonstrates how to use the analyzer programmatically without the GUI.
"""

import cv2
import json
from facial_asymmetry_analyzer import FacialAsymmetryAnalyzer
from datetime import datetime


def example_1_analyze_single_frame():
    """
    Example 1: Analyze a single frame from camera.
    Useful for one-time analysis or integration with existing camera systems.
    """
    print("Example 1: Single Frame Analysis")
    print("-" * 50)
    
    # Initialize analyzer
    analyzer = FacialAsymmetryAnalyzer()
    
    # Capture single frame from camera
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("Failed to capture frame")
        return
    
    # Analyze the frame
    results, annotated_frame, error = analyzer.analyze_frame(frame)
    
    if error:
        print(f"Error: {error}")
        return
    
    # Display results
    print(f"\nOverall Asymmetry: {results['overall_score']:.2f}%")
    print(f"Classification: {results['classification']}")
    print(f"Urgency: {results['recommendations'][1]}")
    
    print("\nRegional Scores:")
    for region, score in results['asymmetry_scores'].items():
        print(f"  {region}: {score:.2f}%")
    
    # Save annotated image
    cv2.imwrite("analysis_result.jpg", annotated_frame)
    print("\nAnnotated image saved as 'analysis_result.jpg'")
    
    return results


def example_2_batch_analysis():
    """
    Example 2: Analyze multiple images in batch.
    Useful for processing pre-recorded images or video frames.
    """
    print("\n\nExample 2: Batch Analysis")
    print("-" * 50)
    
    analyzer = FacialAsymmetryAnalyzer()
    
    # Simulate batch of images (in real use, load from files)
    cap = cv2.VideoCapture(0)
    
    results_list = []
    num_samples = 5
    
    print(f"Capturing {num_samples} samples...")
    
    for i in range(num_samples):
        ret, frame = cap.read()
        if not ret:
            continue
        
        results, _, error = analyzer.analyze_frame(frame)
        if not error and results:
            results_list.append(results['overall_score'])
            print(f"  Sample {i+1}: {results['overall_score']:.2f}%")
    
    cap.release()
    
    if results_list:
        avg_asymmetry = sum(results_list) / len(results_list)
        print(f"\nAverage Asymmetry: {avg_asymmetry:.2f}%")
        print(f"Min: {min(results_list):.2f}%")
        print(f"Max: {max(results_list):.2f}%")


def example_3_custom_reporting():
    """
    Example 3: Create custom analysis reports.
    Shows how to extract and format analysis data.
    """
    print("\n\nExample 3: Custom Reporting")
    print("-" * 50)
    
    analyzer = FacialAsymmetryAnalyzer()
    
    # Capture and analyze
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("Failed to capture frame")
        return
    
    results, _, error = analyzer.analyze_frame(frame)
    
    if error:
        print(f"Error: {error}")
        return
    
    # Create custom report
    custom_report = {
        'patient_id': 'DEMO_001',  # In real use, would be actual patient ID
        'analysis_date': datetime.now().isoformat(),
        'facility': 'Example Clinic',
        'findings': {
            'overall_score': results['overall_score'],
            'classification': results['classification'],
            'risk_level': results['recommendations'][1],
            'requires_followup': results['overall_score'] > 10
        },
        'detailed_measurements': results['asymmetry_scores'],
        'detected_patterns': [
            c['condition'] for c in results['conditions']
        ] if results['conditions'] else []
    }
    
    # Save custom report
    with open('custom_report_example.json', 'w') as f:
        json.dump(custom_report, f, indent=4)
    
    print("Custom report created:")
    print(json.dumps(custom_report, indent=2))


def example_4_threshold_alerts():
    """
    Example 4: Set up custom threshold-based alerts.
    Useful for automated monitoring systems.
    """
    print("\n\nExample 4: Threshold-Based Alerts")
    print("-" * 50)
    
    analyzer = FacialAsymmetryAnalyzer()
    
    # Define custom thresholds
    ALERT_THRESHOLDS = {
        'warning': 10.0,  # Yellow alert
        'urgent': 15.0    # Red alert
    }
    
    # Capture and analyze
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("Failed to capture frame")
        return
    
    results, _, error = analyzer.analyze_frame(frame)
    
    if error:
        print(f"Error: {error}")
        return
    
    score = results['overall_score']
    
    # Check thresholds and generate alerts
    if score >= ALERT_THRESHOLDS['urgent']:
        alert_level = "🚨 URGENT"
        action = "Immediate medical consultation recommended"
    elif score >= ALERT_THRESHOLDS['warning']:
        alert_level = "⚠️  WARNING"
        action = "Schedule medical consultation"
    else:
        alert_level = "✓ NORMAL"
        action = "Continue routine monitoring"
    
    print(f"\nAsymmetry Score: {score:.2f}%")
    print(f"Alert Level: {alert_level}")
    print(f"Recommended Action: {action}")
    
    # In a real system, you might:
    # - Send email/SMS notification
    # - Log to database
    # - Trigger automated workflow
    # - Update patient record


def example_5_api_style_usage():
    """
    Example 5: API-style usage for web services.
    Shows how to wrap the analyzer for REST API or similar.
    """
    print("\n\nExample 5: API-Style Usage")
    print("-" * 50)
    
    def analyze_face_api(image_data):
        """
        Simulates an API endpoint that accepts image data
        and returns JSON analysis results.
        """
        analyzer = FacialAsymmetryAnalyzer()
        
        results, _, error = analyzer.analyze_frame(image_data)
        
        if error:
            return {
                'success': False,
                'error': error,
                'data': None
            }
        
        return {
            'success': True,
            'error': None,
            'data': {
                'overall_asymmetry': round(results['overall_score'], 2),
                'classification': results['classification'],
                'urgency_level': results['recommendations'][1],
                'regional_analysis': {
                    k: round(v, 2) 
                    for k, v in results['asymmetry_scores'].items()
                },
                'recommendations': results['recommendations'][0],
                'detected_conditions': results['conditions']
            }
        }
    
    # Simulate API call
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()
    
    if ret:
        api_response = analyze_face_api(frame)
        print("\nAPI Response:")
        print(json.dumps(api_response, indent=2))


def main():
    """Run all examples."""
    print("=" * 60)
    print("FACIAL ASYMMETRY ANALYZER - INTEGRATION EXAMPLES")
    print("=" * 60)
    print("\nThese examples show how to integrate the analyzer")
    print("into your own applications.\n")
    
    try:
        # Run examples (comment out any you don't want to run)
        example_1_analyze_single_frame()
        
        # Uncomment to run other examples:
        # example_2_batch_analysis()
        # example_3_custom_reporting()
        # example_4_threshold_alerts()
        # example_5_api_style_usage()
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        print("Make sure:")
        print("  1. Camera is connected")
        print("  2. Camera permissions granted")
        print("  3. All dependencies installed")
    
    print("\n" + "=" * 60)
    print("Examples complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
