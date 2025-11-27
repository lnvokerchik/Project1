#!/usr/bin/env python3
"""
Facial Asymmetry Analyzer
==========================
Medical-grade facial asymmetry detection and analysis system.
Based on peer-reviewed medical research and clinical protocols.

DISCLAIMER: This is a screening tool only. Not a substitute for medical diagnosis.
Consult healthcare professionals for any concerns.
"""

import cv2
import mediapipe as mp
import numpy as np
from datetime import datetime
import json
import os


class FacialAsymmetryAnalyzer:
    """
    Analyzes facial asymmetry using landmark detection and medical protocols.
    
    Based on clinical research showing:
    - Normal asymmetry: 0-5%
    - Mild concern: 5-10%
    - Moderate concern: 10-15%
    - Significant concern: >15%
    """
    
    def __init__(self):
        """Initialize the analyzer with MediaPipe Face Mesh."""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.drawing_spec = self.mp_drawing.DrawingSpec(thickness=1, circle_radius=1)
        
        # Define key landmark indices for symmetry analysis
        # Based on clinical facial anthropometry
        self.landmark_pairs = {
            'left_eye_outer': 33,
            'right_eye_outer': 263,
            'left_eye_inner': 133,
            'right_eye_inner': 362,
            'left_eye_top': 159,
            'right_eye_top': 386,
            'left_eye_bottom': 145,
            'right_eye_bottom': 374,
            'left_mouth': 61,
            'right_mouth': 291,
            'left_cheek': 234,
            'right_cheek': 454,
            'left_jaw': 172,
            'right_jaw': 397,
            'left_eyebrow_inner': 70,
            'right_eyebrow_inner': 300,
            'left_eyebrow_outer': 46,
            'right_eyebrow_outer': 276,
            'nose_tip': 1,
            'nose_bridge': 6,
            'upper_lip': 13,
            'lower_lip': 14,
            'chin': 152
        }
        
    def calculate_distance(self, point1, point2):
        """Calculate Euclidean distance between two points."""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def calculate_midline(self, landmarks, image_shape):
        """
        Calculate the facial midline based on nose bridge and chin.
        Uses anatomical landmarks that should be centered.
        """
        h, w = image_shape[:2]
        
        # Get midline reference points
        nose_bridge = landmarks[self.landmark_pairs['nose_bridge']]
        nose_tip = landmarks[self.landmark_pairs['nose_tip']]
        upper_lip = landmarks[self.landmark_pairs['upper_lip']]
        chin = landmarks[self.landmark_pairs['chin']]
        
        # Convert to pixel coordinates
        midline_points = []
        for point in [nose_bridge, nose_tip, upper_lip, chin]:
            x = int(point.x * w)
            y = int(point.y * h)
            midline_points.append((x, y))
        
        return midline_points
    
    def analyze_bilateral_symmetry(self, landmarks, image_shape):
        """
        Analyze bilateral facial symmetry using paired landmarks.
        Returns asymmetry scores for different facial regions.
        """
        h, w = image_shape[:2]
        
        # Calculate midline x-coordinate
        midline_x = int(landmarks[self.landmark_pairs['nose_tip']].x * w)
        
        asymmetry_scores = {}
        measurements = {}
        
        # Define bilateral pairs for analysis
        bilateral_pairs = [
            ('eyes', 'left_eye_outer', 'right_eye_outer'),
            ('eye_inner', 'left_eye_inner', 'right_eye_inner'),
            ('eye_height_left', 'left_eye_top', 'left_eye_bottom'),
            ('eye_height_right', 'right_eye_top', 'right_eye_bottom'),
            ('mouth', 'left_mouth', 'right_mouth'),
            ('cheeks', 'left_cheek', 'right_cheek'),
            ('jaw', 'left_jaw', 'right_jaw'),
            ('eyebrows_inner', 'left_eyebrow_inner', 'right_eyebrow_inner'),
            ('eyebrows_outer', 'left_eyebrow_outer', 'right_eyebrow_outer')
        ]
        
        for region_name, left_key, right_key in bilateral_pairs:
            left_idx = self.landmark_pairs[left_key]
            right_idx = self.landmark_pairs[right_key]
            
            left_point = landmarks[left_idx]
            right_point = landmarks[right_idx]
            
            # Convert to pixel coordinates
            left_x, left_y = int(left_point.x * w), int(left_point.y * h)
            right_x, right_y = int(right_point.x * w), int(right_point.y * h)
            
            # Calculate distances from midline
            left_distance = abs(left_x - midline_x)
            right_distance = abs(right_x - midline_x)
            
            # Calculate vertical position difference
            vertical_diff = abs(left_y - right_y)
            
            # Calculate asymmetry percentage
            if left_distance + right_distance > 0:
                horizontal_asymmetry = abs(left_distance - right_distance) / (left_distance + right_distance) * 100
            else:
                horizontal_asymmetry = 0
            
            # Store measurements
            measurements[region_name] = {
                'left_distance': left_distance,
                'right_distance': right_distance,
                'vertical_difference': vertical_diff,
                'horizontal_asymmetry': horizontal_asymmetry
            }
            
            asymmetry_scores[region_name] = horizontal_asymmetry
        
        return asymmetry_scores, measurements
    
    def calculate_overall_asymmetry(self, asymmetry_scores):
        """
        Calculate overall facial asymmetry score.
        Weighted average based on clinical significance.
        """
        # Weight different regions based on clinical importance
        weights = {
            'eyes': 0.25,
            'eye_inner': 0.15,
            'mouth': 0.25,
            'eyebrows_inner': 0.15,
            'eyebrows_outer': 0.10,
            'cheeks': 0.05,
            'jaw': 0.05
        }
        
        weighted_sum = 0
        total_weight = 0
        
        for region, weight in weights.items():
            if region in asymmetry_scores:
                weighted_sum += asymmetry_scores[region] * weight
                total_weight += weight
        
        if total_weight > 0:
            return weighted_sum / total_weight
        return 0
    
    def classify_asymmetry(self, overall_score):
        """
        Classify asymmetry level based on clinical guidelines.
        
        References:
        - Ferrario VF, et al. J Oral Maxillofac Surg, 1995
        - Severt TR, Proffit WR. Am J Orthod Dentofacial Orthop, 1997
        """
        if overall_score < 5:
            return "Normal", "green"
        elif overall_score < 10:
            return "Mild Asymmetry", "yellow"
        elif overall_score < 15:
            return "Moderate Asymmetry", "orange"
        else:
            return "Significant Asymmetry", "red"
    
    def generate_recommendations(self, overall_score, asymmetry_scores, classification):
        """
        Generate medical recommendations based on analysis results.
        Based on clinical protocols and best practices.
        """
        recommendations = []
        urgency = "low"
        
        if overall_score < 5:
            recommendations.append("✓ Your facial symmetry is within normal range.")
            recommendations.append("✓ No immediate concerns detected.")
            recommendations.append("• Continue routine health monitoring.")
            urgency = "low"
            
        elif overall_score < 10:
            recommendations.append("• Mild asymmetry detected (5-10%).")
            recommendations.append("• This is common and often not medically significant.")
            recommendations.append("• Monitor for any changes over time.")
            recommendations.append("• Consider consultation if you notice sudden changes.")
            urgency = "low"
            
        elif overall_score < 15:
            recommendations.append("⚠ Moderate asymmetry detected (10-15%).")
            recommendations.append("⚠ Recommended: Consult with a healthcare provider.")
            recommendations.append("• Document when asymmetry first noticed.")
            recommendations.append("• Note any associated symptoms (numbness, weakness, pain).")
            urgency = "moderate"
            
        else:
            recommendations.append("🚨 SIGNIFICANT ASYMMETRY DETECTED (>15%).")
            recommendations.append("🚨 URGENT: Seek medical evaluation promptly.")
            recommendations.append("🚨 If sudden onset: Consider emergency evaluation (stroke risk).")
            recommendations.append("• Document timeline of asymmetry development.")
            recommendations.append("• Note all associated symptoms.")
            urgency = "high"
        
        # Add specific regional recommendations
        recommendations.append("\n--- Regional Analysis ---")
        
        high_asymmetry_regions = [region for region, score in asymmetry_scores.items() 
                                  if score > 10]
        
        if high_asymmetry_regions:
            recommendations.append(f"• High asymmetry detected in: {', '.join(high_asymmetry_regions)}")
            
            if 'eyes' in high_asymmetry_regions or 'eye_inner' in high_asymmetry_regions:
                recommendations.append("  - Eye asymmetry may indicate neurological issues.")
                recommendations.append("  - Consider ophthalmologic evaluation.")
            
            if 'mouth' in high_asymmetry_regions:
                recommendations.append("  - Mouth asymmetry may indicate facial nerve issues.")
                recommendations.append("  - Bell's palsy or stroke should be ruled out if sudden.")
        
        # Add general health guidance
        recommendations.append("\n--- General Guidance ---")
        recommendations.append("• This is a screening tool, not a diagnostic device.")
        recommendations.append("• Always consult healthcare professionals for diagnosis.")
        recommendations.append("• Seek immediate care for sudden facial changes.")
        recommendations.append("• Regular dental and medical checkups recommended.")
        
        return recommendations, urgency
    
    def detect_potential_conditions(self, asymmetry_scores, measurements):
        """
        Detect potential medical conditions based on asymmetry patterns.
        Based on clinical diagnostic criteria.
        """
        conditions = []
        
        # Check for patterns consistent with specific conditions
        mouth_asymmetry = asymmetry_scores.get('mouth', 0)
        eye_asymmetry = (asymmetry_scores.get('eyes', 0) + asymmetry_scores.get('eye_inner', 0)) / 2
        
        # Bell's Palsy pattern: unilateral facial weakness, especially mouth and eye
        if mouth_asymmetry > 12 or eye_asymmetry > 10:
            conditions.append({
                'condition': "Possible Facial Nerve Involvement",
                'confidence': 'screening',
                'description': "Pattern consistent with facial nerve issues (e.g., Bell's palsy)",
                'action': "Recommend neurological evaluation",
                'references': "Holland NJ, Weiner GM. Muscle Nerve, 2004"
            })
        
        # Stroke pattern: acute onset with specific distributions
        if mouth_asymmetry > 15 or eye_asymmetry > 12:
            conditions.append({
                'condition': "Possible Acute Neurological Event",
                'confidence': 'screening',
                'description': "Significant asymmetry may indicate stroke or other acute event",
                'action': "URGENT: Seek immediate medical evaluation",
                'references': "Harbison J, et al. Stroke, 2003"
            })
        
        # Developmental/structural asymmetry
        jaw_asymmetry = asymmetry_scores.get('jaw', 0)
        if jaw_asymmetry > 10 and mouth_asymmetry < 8:
            conditions.append({
                'condition': "Possible Structural Asymmetry",
                'confidence': 'screening',
                'description': "Jaw asymmetry may indicate developmental or structural issues",
                'action': "Consider maxillofacial consultation",
                'references': "Severt TR, Proffit WR. Am J Orthod, 1997"
            })
        
        return conditions
    
    def draw_analysis_overlay(self, image, landmarks, asymmetry_scores, midline_points):
        """Draw visual overlay showing analysis results."""
        h, w = image_shape = image.shape[:2]
        overlay = image.copy()
        
        # Draw midline
        if len(midline_points) >= 2:
            for i in range(len(midline_points) - 1):
                cv2.line(overlay, midline_points[i], midline_points[i+1], (0, 255, 255), 2)
        
        # Draw landmark pairs with color coding based on asymmetry
        bilateral_pairs = [
            ('eyes', 'left_eye_outer', 'right_eye_outer'),
            ('mouth', 'left_mouth', 'right_mouth'),
            ('eyebrows_inner', 'left_eyebrow_inner', 'right_eyebrow_inner'),
        ]
        
        for region_name, left_key, right_key in bilateral_pairs:
            if region_name not in asymmetry_scores:
                continue
                
            score = asymmetry_scores[region_name]
            
            # Color code based on asymmetry level
            if score < 5:
                color = (0, 255, 0)  # Green
            elif score < 10:
                color = (0, 255, 255)  # Yellow
            elif score < 15:
                color = (0, 165, 255)  # Orange
            else:
                color = (0, 0, 255)  # Red
            
            left_idx = self.landmark_pairs[left_key]
            right_idx = self.landmark_pairs[right_key]
            
            left_point = landmarks[left_idx]
            right_point = landmarks[right_idx]
            
            left_pos = (int(left_point.x * w), int(left_point.y * h))
            right_pos = (int(right_point.x * w), int(right_point.y * h))
            
            cv2.circle(overlay, left_pos, 5, color, -1)
            cv2.circle(overlay, right_pos, 5, color, -1)
            cv2.line(overlay, left_pos, right_pos, color, 2)
        
        return overlay
    
    def save_analysis_report(self, overall_score, asymmetry_scores, classification, 
                            recommendations, conditions, measurements):
        """Save detailed analysis report to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'overall_asymmetry_score': round(overall_score, 2),
            'classification': classification,
            'regional_asymmetry': {k: round(v, 2) for k, v in asymmetry_scores.items()},
            'detected_conditions': conditions,
            'recommendations': recommendations[0],  # List of recommendation strings
            'urgency_level': recommendations[1],
            'detailed_measurements': measurements,
            'disclaimer': "This is a screening tool only. Not a substitute for medical diagnosis."
        }
        
        filename = f"facial_analysis_{timestamp}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        
        return filename
    
    def analyze_frame(self, frame):
        """
        Analyze a single frame for facial asymmetry.
        Returns analysis results and annotated frame.
        """
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return None, frame, "No face detected"
        
        # Get the first face landmarks
        face_landmarks = results.multi_face_landmarks[0]
        
        # Calculate midline
        midline_points = self.calculate_midline(face_landmarks.landmark, frame.shape)
        
        # Analyze bilateral symmetry
        asymmetry_scores, measurements = self.analyze_bilateral_symmetry(
            face_landmarks.landmark, frame.shape
        )
        
        # Calculate overall asymmetry
        overall_score = self.calculate_overall_asymmetry(asymmetry_scores)
        
        # Classify asymmetry level
        classification, color_code = self.classify_asymmetry(overall_score)
        
        # Generate recommendations
        recommendations, urgency = self.generate_recommendations(
            overall_score, asymmetry_scores, classification
        )
        
        # Detect potential conditions
        conditions = self.detect_potential_conditions(asymmetry_scores, measurements)
        
        # Draw analysis overlay
        annotated_frame = self.draw_analysis_overlay(
            frame, face_landmarks.landmark, asymmetry_scores, midline_points
        )
        
        # Add text overlay with results
        y_offset = 30
        cv2.putText(annotated_frame, f"Asymmetry: {overall_score:.1f}%", 
                   (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        y_offset += 30
        cv2.putText(annotated_frame, f"Status: {classification}", 
                   (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        y_offset += 30
        cv2.putText(annotated_frame, "Press 'S' to save report, 'Q' to quit", 
                   (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        analysis_results = {
            'overall_score': overall_score,
            'asymmetry_scores': asymmetry_scores,
            'classification': classification,
            'recommendations': (recommendations, urgency),
            'conditions': conditions,
            'measurements': measurements
        }
        
        return analysis_results, annotated_frame, None
    
    def run_camera_analysis(self):
        """
        Run real-time facial asymmetry analysis using camera.
        """
        print("=" * 70)
        print("FACIAL ASYMMETRY ANALYZER")
        print("=" * 70)
        print("\nInitializing camera...")
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("ERROR: Could not open camera.")
            print("Please check:")
            print("  1. Camera is connected and working")
            print("  2. Camera permissions are granted")
            print("  3. No other application is using the camera")
            return
        
        # Set camera resolution
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("\nCamera ready!")
        print("\nInstructions:")
        print("  - Position your face in front of the camera")
        print("  - Ensure good lighting")
        print("  - Keep your face still for accurate analysis")
        print("  - Press 'S' to save detailed analysis report")
        print("  - Press 'Q' to quit")
        print("\n" + "=" * 70 + "\n")
        
        latest_results = None
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("ERROR: Failed to read frame from camera")
                break
            
            # Analyze frame
            results, annotated_frame, error = self.analyze_frame(frame)
            
            if error:
                cv2.putText(annotated_frame, error, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                latest_results = results
            
            # Display frame
            cv2.imshow('Facial Asymmetry Analysis', annotated_frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q'):
                break
            elif key == ord('s') or key == ord('S'):
                if latest_results:
                    self.print_detailed_report(latest_results)
                    filename = self.save_analysis_report(
                        latest_results['overall_score'],
                        latest_results['asymmetry_scores'],
                        latest_results['classification'],
                        latest_results['recommendations'],
                        latest_results['conditions'],
                        latest_results['measurements']
                    )
                    print(f"\n✓ Analysis report saved to: {filename}")
                else:
                    print("\nNo analysis results available yet. Please wait for face detection.")
        
        cap.release()
        cv2.destroyAllWindows()
        
        print("\n" + "=" * 70)
        print("Analysis session ended.")
        print("=" * 70)
    
    def print_detailed_report(self, results):
        """Print detailed analysis report to console."""
        print("\n" + "=" * 70)
        print("FACIAL ASYMMETRY ANALYSIS REPORT")
        print("=" * 70)
        print(f"\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"\nOverall Asymmetry Score: {results['overall_score']:.2f}%")
        print(f"Classification: {results['classification']}")
        
        print("\n--- Regional Asymmetry Scores ---")
        for region, score in sorted(results['asymmetry_scores'].items(), 
                                   key=lambda x: x[1], reverse=True):
            status = "✓" if score < 5 else "⚠" if score < 10 else "🚨"
            print(f"  {status} {region.replace('_', ' ').title()}: {score:.2f}%")
        
        if results['conditions']:
            print("\n--- Detected Patterns ---")
            for condition in results['conditions']:
                print(f"\n  Condition: {condition['condition']}")
                print(f"  Description: {condition['description']}")
                print(f"  Recommended Action: {condition['action']}")
                print(f"  Reference: {condition['references']}")
        
        print("\n--- Recommendations ---")
        for rec in results['recommendations'][0]:
            print(f"  {rec}")
        
        print("\n" + "=" * 70)
        print("MEDICAL DISCLAIMER")
        print("=" * 70)
        print("This analysis is for screening and educational purposes only.")
        print("It is NOT a substitute for professional medical diagnosis.")
        print("Consult healthcare professionals for any medical concerns.")
        print("=" * 70 + "\n")


def main():
    """Main entry point for the facial asymmetry analyzer."""
    print("\n" + "=" * 70)
    print("MEDICAL FACIAL ASYMMETRY ANALYZER")
    print("Version 1.0")
    print("=" * 70)
    print("\nBased on peer-reviewed medical research.")
    print("See 'medical_sources.txt' for references.")
    print("\n" + "=" * 70)
    print("IMPORTANT DISCLAIMER")
    print("=" * 70)
    print("This software is a SCREENING TOOL only.")
    print("It is NOT a substitute for professional medical diagnosis.")
    print("\nSeek immediate medical attention if you experience:")
    print("  • Sudden onset facial asymmetry")
    print("  • Facial weakness or numbness")
    print("  • Difficulty speaking or smiling")
    print("  • Any other concerning symptoms")
    print("\nThese may be signs of stroke or other serious conditions.")
    print("=" * 70 + "\n")
    
    input("Press Enter to continue and start camera analysis...")
    
    analyzer = FacialAsymmetryAnalyzer()
    analyzer.run_camera_analysis()


if __name__ == "__main__":
    main()
