#!/usr/bin/env python3
"""
Facial Asymmetry Analyzer - Command Line Interface

Usage:
    python cli.py --image path/to/image.jpg
    python cli.py --camera
    python cli.py --image photo.jpg --output report.txt
    python cli.py --image photo.jpg --json
"""

import argparse
import json
import sys
import cv2
import numpy as np
from pathlib import Path

from facial_landmarks import FaceLandmarkDetector, CameraCapture
from asymmetry_analyzer import FacialAsymmetryAnalyzer, format_analysis_report
from ai_recommendations import AIRecommendationEngine


def print_banner():
    """Print the application banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║         FACIAL ASYMMETRY ANALYZER - CLI Version              ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Scientifically-based facial symmetry analysis tool          ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_disclaimer():
    """Print the medical disclaimer."""
    disclaimer = """
    ⚠️  MEDICAL DISCLAIMER ⚠️
    ═══════════════════════════════════════════════════════════════
    This tool is for EDUCATIONAL and SCREENING purposes only.
    It is NOT a substitute for professional medical diagnosis.
    
    • Always consult qualified healthcare providers for medical concerns
    • If you experience sudden facial changes, seek IMMEDIATE medical attention
    • This software is not FDA/CE approved as a medical device
    ═══════════════════════════════════════════════════════════════
    """
    print(disclaimer)


def analyze_image_file(image_path: str, output_json: bool = False) -> dict:
    """
    Analyze an image file for facial asymmetry.
    
    Args:
        image_path: Path to the image file
        output_json: If True, return raw JSON-serializable dict
        
    Returns:
        Analysis results dictionary
    """
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image: {image_path}")
    
    print(f"\n📷 Loaded image: {image_path}")
    print(f"   Dimensions: {image.shape[1]}x{image.shape[0]}")
    
    # Detect landmarks
    print("\n🔍 Detecting facial landmarks...")
    detector = FaceLandmarkDetector(static_image_mode=True)
    landmarks = detector.detect(image)
    
    if landmarks is None:
        raise ValueError("No face detected in image. Please ensure the face is clearly visible.")
    
    print("   ✓ Face detected successfully")
    print("   ✓ 468 landmarks identified")
    
    # Perform analysis
    print("\n📊 Analyzing facial asymmetry...")
    analyzer = FacialAsymmetryAnalyzer()
    analysis = analyzer.analyze_full_face(landmarks)
    
    # Generate AI recommendations
    print("🤖 Generating AI recommendations...")
    ai_engine = AIRecommendationEngine()
    recommendations = ai_engine.generate_recommendation(analysis)
    
    # Prepare results
    results = {
        'image_path': image_path,
        'analysis': {
            'overall_asymmetry_percent': round(analysis.overall_asymmetry_percent, 2),
            'overall_level': analysis.overall_level.value,
            'requires_urgent_attention': analysis.requires_urgent_attention,
            'regions': {
                'eyes': {
                    'asymmetry_percent': round(analysis.eye_analysis.overall_asymmetry_percent, 2),
                    'level': analysis.eye_analysis.level.value
                },
                'eyebrows': {
                    'asymmetry_percent': round(analysis.eyebrow_analysis.overall_asymmetry_percent, 2),
                    'level': analysis.eyebrow_analysis.level.value
                },
                'nose': {
                    'asymmetry_percent': round(analysis.nose_analysis.overall_asymmetry_percent, 2),
                    'level': analysis.nose_analysis.level.value
                },
                'mouth': {
                    'asymmetry_percent': round(analysis.mouth_analysis.overall_asymmetry_percent, 2),
                    'level': analysis.mouth_analysis.level.value
                },
                'jaw': {
                    'asymmetry_percent': round(analysis.jaw_analysis.overall_asymmetry_percent, 2),
                    'level': analysis.jaw_analysis.level.value
                },
                'cheeks': {
                    'asymmetry_percent': round(analysis.cheek_analysis.overall_asymmetry_percent, 2),
                    'level': analysis.cheek_analysis.level.value
                }
            },
            'concerns': [c.value for c in analysis.primary_concerns],
            'detailed_findings': analysis.detailed_findings
        },
        'recommendations': {
            'summary': recommendations.summary,
            'risk_assessment': recommendations.risk_assessment,
            'action_items': recommendations.action_items,
            'lifestyle_recommendations': recommendations.lifestyle_recommendations,
            'warning_signs': recommendations.when_to_seek_help,
            'follow_up_timeline': recommendations.follow_up_timeline
        }
    }
    
    # Store full analysis for text report
    results['_full_analysis'] = analysis
    results['_recommendations'] = recommendations
    
    # Optionally save annotated image
    annotated = detector.draw_landmarks(image, landmarks)
    annotated_path = str(Path(image_path).stem) + '_analyzed.jpg'
    cv2.imwrite(annotated_path, annotated)
    print(f"\n📸 Annotated image saved: {annotated_path}")
    
    detector.close()
    
    return results


def run_camera_analysis():
    """Run real-time camera analysis."""
    print("\n📷 Starting camera...")
    print("   Press 'c' to capture and analyze")
    print("   Press 'q' to quit\n")
    
    camera = CameraCapture()
    if not camera.is_opened():
        print("❌ Error: Could not open camera")
        return
    
    detector = FaceLandmarkDetector(static_image_mode=False)
    analyzer = FacialAsymmetryAnalyzer()
    
    while True:
        frame = camera.read_frame()
        if frame is None:
            continue
        
        # Mirror the frame for natural viewing
        display_frame = cv2.flip(frame, 1)
        
        # Detect landmarks for preview
        landmarks = detector.detect(display_frame)
        
        if landmarks:
            # Draw landmarks on preview
            display_frame = detector.draw_landmarks(display_frame, landmarks, 
                                                     draw_mesh=False, 
                                                     draw_contours=True)
            cv2.putText(display_frame, "Face Detected - Press 'c' to analyze", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            cv2.putText(display_frame, "No face detected", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        cv2.imshow('Facial Asymmetry Analyzer', display_frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('c') and landmarks:
            print("\n" + "="*60)
            print("CAPTURING AND ANALYZING...")
            print("="*60)
            
            # Perform full analysis
            analysis = analyzer.analyze_full_face(landmarks)
            
            # Generate recommendations
            ai_engine = AIRecommendationEngine()
            recommendations = ai_engine.generate_recommendation(analysis)
            
            # Print report
            print(format_analysis_report(analysis))
            print(ai_engine.format_recommendation(recommendations))
            
            # Save captured frame
            cv2.imwrite('captured_analysis.jpg', display_frame)
            print("\n📸 Captured image saved: captured_analysis.jpg")
    
    camera.release()
    detector.close()
    cv2.destroyAllWindows()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Facial Asymmetry Analyzer - Scientifically-based facial symmetry analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --image photo.jpg           Analyze a single image
  python cli.py --image photo.jpg --json    Output results as JSON
  python cli.py --image photo.jpg -o report.txt  Save report to file
  python cli.py --camera                    Real-time camera analysis

DISCLAIMER: This tool is for educational purposes only.
            Not a substitute for professional medical diagnosis.
        """
    )
    
    parser.add_argument('--image', '-i', type=str, help='Path to image file to analyze')
    parser.add_argument('--camera', '-c', action='store_true', help='Use webcam for real-time analysis')
    parser.add_argument('--output', '-o', type=str, help='Save report to file')
    parser.add_argument('--json', '-j', action='store_true', help='Output results as JSON')
    parser.add_argument('--no-disclaimer', action='store_true', help='Skip disclaimer (for automation)')
    
    args = parser.parse_args()
    
    # Print banner
    if not args.json:
        print_banner()
        if not args.no_disclaimer:
            print_disclaimer()
            input("Press Enter to acknowledge the disclaimer and continue...")
    
    # Validate arguments
    if not args.image and not args.camera:
        parser.print_help()
        print("\n❌ Error: Please specify --image or --camera")
        sys.exit(1)
    
    try:
        if args.camera:
            run_camera_analysis()
        else:
            # Analyze image file
            results = analyze_image_file(args.image, args.json)
            
            if args.json:
                # Remove internal objects for JSON output
                output = {k: v for k, v in results.items() if not k.startswith('_')}
                print(json.dumps(output, indent=2))
            else:
                # Print text report
                analysis = results['_full_analysis']
                recommendations = results['_recommendations']
                
                print("\n" + format_analysis_report(analysis))
                
                ai_engine = AIRecommendationEngine()
                print(ai_engine.format_recommendation(recommendations))
            
            # Save to file if requested
            if args.output:
                with open(args.output, 'w') as f:
                    if args.json:
                        output = {k: v for k, v in results.items() if not k.startswith('_')}
                        json.dump(output, f, indent=2)
                    else:
                        analysis = results['_full_analysis']
                        recommendations = results['_recommendations']
                        f.write(format_analysis_report(analysis))
                        f.write("\n\n")
                        ai_engine = AIRecommendationEngine()
                        f.write(ai_engine.format_recommendation(recommendations))
                print(f"\n📄 Report saved to: {args.output}")
    
    except ValueError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
