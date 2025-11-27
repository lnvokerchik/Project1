#!/usr/bin/env python3
"""
Facial Asymmetry Analysis and Abnormality Detection System
Uses medically validated methods to analyze facial symmetry and detect potential abnormalities.
"""

import cv2
import mediapipe as mp
import numpy as np
import json
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import math

class FacialAsymmetryAnalyzer:
    """
    Analyzes facial asymmetry using facial landmarks and provides medical insights.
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
        
        # Key facial landmarks indices (MediaPipe Face Mesh)
        # These correspond to medically significant facial features
        self.landmark_indices = {
            'forehead_center': 10,
            'chin_center': 175,
            'nose_tip': 4,
            'left_eye_outer': 33,
            'right_eye_outer': 263,
            'left_eye_inner': 133,
            'right_eye_inner': 362,
            'left_eyebrow_outer': 70,
            'right_eyebrow_outer': 300,
            'left_mouth_corner': 61,
            'right_mouth_corner': 291,
            'left_cheek': 116,
            'right_cheek': 345,
            'jaw_left': 172,
            'jaw_right': 397,
            'nose_left': 131,
            'nose_right': 360,
        }
        
        # Normal asymmetry thresholds (based on medical literature)
        # Values are in pixels normalized to face width
        self.asymmetry_thresholds = {
            'eye_asymmetry': 0.05,  # 5% of face width
            'eyebrow_asymmetry': 0.05,
            'mouth_asymmetry': 0.03,
            'jaw_asymmetry': 0.06,
            'nose_asymmetry': 0.04,
            'overall_facial_asymmetry': 0.08,
        }
    
    def get_landmark_coordinates(self, landmarks, image_width: int, image_height: int) -> Dict[str, Tuple[float, float]]:
        """
        Extract landmark coordinates from MediaPipe results.
        
        Args:
            landmarks: MediaPipe landmark results
            image_width: Width of the image
            image_height: Height of the image
            
        Returns:
            Dictionary mapping landmark names to (x, y) coordinates
        """
        coords = {}
        for name, index in self.landmark_indices.items():
            landmark = landmarks.landmark[index]
            x = landmark.x * image_width
            y = landmark.y * image_height
            coords[name] = (x, y)
        return coords
    
    def calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points."""
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def calculate_midpoint(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> Tuple[float, float]:
        """Calculate midpoint between two points."""
        return ((point1[0] + point2[0]) / 2, (point1[1] + point2[1]) / 2)
    
    def calculate_facial_midline(self, coords: Dict[str, Tuple[float, float]]) -> Tuple[float, float, float]:
        """
        Calculate facial midline using forehead and chin points.
        Returns (midpoint_x, midpoint_y, angle) of the midline.
        """
        forehead = coords['forehead_center']
        chin = coords['chin_center']
        midpoint = self.calculate_midpoint(forehead, chin)
        
        # Calculate angle of midline
        dx = chin[0] - forehead[0]
        dy = chin[1] - forehead[1]
        angle = math.atan2(dy, dx) * 180 / math.pi
        
        return midpoint[0], midpoint[1], angle
    
    def calculate_asymmetry_metrics(self, coords: Dict[str, Tuple[float, float]], 
                                   image_width: int) -> Dict[str, float]:
        """
        Calculate various asymmetry metrics based on facial landmarks.
        
        Args:
            coords: Dictionary of landmark coordinates
            image_width: Width of the image for normalization
            
        Returns:
            Dictionary of asymmetry metrics
        """
        metrics = {}
        
        # Calculate facial midline
        midline_x, midline_y, midline_angle = self.calculate_facial_midline(coords)
        
        # Face width for normalization
        face_width = abs(coords['left_cheek'][0] - coords['right_cheek'][0])
        if face_width == 0:
            face_width = image_width
        
        # 1. Eye asymmetry (vertical and horizontal)
        left_eye_center = self.calculate_midpoint(coords['left_eye_outer'], coords['left_eye_inner'])
        right_eye_center = self.calculate_midpoint(coords['right_eye_outer'], coords['right_eye_inner'])
        
        eye_horizontal_diff = abs(left_eye_center[0] - right_eye_center[0])
        eye_vertical_diff = abs(left_eye_center[1] - right_eye_center[1])
        metrics['eye_horizontal_asymmetry'] = eye_horizontal_diff / face_width
        metrics['eye_vertical_asymmetry'] = eye_vertical_diff / face_width
        
        # Distance from midline
        left_eye_to_midline = abs(left_eye_center[0] - midline_x)
        right_eye_to_midline = abs(right_eye_center[0] - midline_x)
        metrics['eye_midline_asymmetry'] = abs(left_eye_to_midline - right_eye_to_midline) / face_width
        
        # 2. Eyebrow asymmetry
        left_eyebrow_to_midline = abs(coords['left_eyebrow_outer'][0] - midline_x)
        right_eyebrow_to_midline = abs(coords['right_eyebrow_outer'][0] - midline_x)
        eyebrow_vertical_diff = abs(coords['left_eyebrow_outer'][1] - coords['right_eyebrow_outer'][1])
        metrics['eyebrow_horizontal_asymmetry'] = abs(left_eyebrow_to_midline - right_eyebrow_to_midline) / face_width
        metrics['eyebrow_vertical_asymmetry'] = eyebrow_vertical_diff / face_width
        
        # 3. Mouth asymmetry
        mouth_center = self.calculate_midpoint(coords['left_mouth_corner'], coords['right_mouth_corner'])
        mouth_to_midline = abs(mouth_center[0] - midline_x)
        mouth_corner_diff = abs(coords['left_mouth_corner'][1] - coords['right_mouth_corner'][1])
        metrics['mouth_horizontal_asymmetry'] = mouth_to_midline / face_width
        metrics['mouth_vertical_asymmetry'] = mouth_corner_diff / face_width
        
        # 4. Jaw asymmetry
        jaw_left_to_midline = abs(coords['jaw_left'][0] - midline_x)
        jaw_right_to_midline = abs(coords['jaw_right'][0] - midline_x)
        jaw_vertical_diff = abs(coords['jaw_left'][1] - coords['jaw_right'][1])
        metrics['jaw_horizontal_asymmetry'] = abs(jaw_left_to_midline - jaw_right_to_midline) / face_width
        metrics['jaw_vertical_asymmetry'] = jaw_vertical_diff / face_width
        
        # 5. Nose asymmetry
        nose_to_midline = abs(coords['nose_tip'][0] - midline_x)
        nose_left_to_midline = abs(coords['nose_left'][0] - midline_x)
        nose_right_to_midline = abs(coords['nose_right'][0] - midline_x)
        metrics['nose_deviation'] = nose_to_midline / face_width
        metrics['nose_base_asymmetry'] = abs(nose_left_to_midline - nose_right_to_midline) / face_width
        
        # 6. Overall facial asymmetry score (weighted average)
        overall_score = (
            metrics['eye_midline_asymmetry'] * 0.25 +
            metrics['eyebrow_horizontal_asymmetry'] * 0.15 +
            metrics['mouth_horizontal_asymmetry'] * 0.20 +
            metrics['jaw_horizontal_asymmetry'] * 0.25 +
            metrics['nose_deviation'] * 0.15
        )
        metrics['overall_asymmetry_score'] = overall_score
        
        return metrics
    
    def analyze_abnormalities(self, metrics: Dict[str, float]) -> Dict[str, any]:
        """
        Analyze metrics to detect potential abnormalities.
        
        Args:
            metrics: Dictionary of asymmetry metrics
            
        Returns:
            Dictionary containing analysis results and recommendations
        """
        abnormalities = []
        severity_scores = []
        recommendations = []
        
        # Check each metric against thresholds
        if metrics['eye_midline_asymmetry'] > self.asymmetry_thresholds['eye_asymmetry']:
            severity = 'moderate' if metrics['eye_midline_asymmetry'] < 0.10 else 'severe'
            abnormalities.append({
                'feature': 'Eye Alignment',
                'severity': severity,
                'value': metrics['eye_midline_asymmetry'],
                'threshold': self.asymmetry_thresholds['eye_asymmetry']
            })
            severity_scores.append(2 if severity == 'severe' else 1)
            if severity == 'severe':
                recommendations.append("Consider consulting an ophthalmologist or maxillofacial surgeon for evaluation of orbital asymmetry.")
            else:
                recommendations.append("Minor eye asymmetry detected. Monitor if it changes over time.")
        
        if metrics['eyebrow_horizontal_asymmetry'] > self.asymmetry_thresholds['eyebrow_asymmetry']:
            severity = 'moderate' if metrics['eyebrow_horizontal_asymmetry'] < 0.10 else 'severe'
            abnormalities.append({
                'feature': 'Eyebrow Position',
                'severity': severity,
                'value': metrics['eyebrow_horizontal_asymmetry'],
                'threshold': self.asymmetry_thresholds['eyebrow_asymmetry']
            })
            severity_scores.append(2 if severity == 'severe' else 1)
            recommendations.append("Eyebrow asymmetry may indicate facial nerve issues or muscle imbalances. Consider neurological evaluation if accompanied by other symptoms.")
        
        if metrics['mouth_horizontal_asymmetry'] > self.asymmetry_thresholds['mouth_asymmetry']:
            severity = 'moderate' if metrics['mouth_horizontal_asymmetry'] < 0.08 else 'severe'
            abnormalities.append({
                'feature': 'Mouth Position',
                'severity': severity,
                'value': metrics['mouth_horizontal_asymmetry'],
                'threshold': self.asymmetry_thresholds['mouth_asymmetry']
            })
            severity_scores.append(2 if severity == 'severe' else 1)
            if severity == 'severe':
                recommendations.append("Significant mouth asymmetry detected. This may indicate Bell's palsy, stroke, or TMJ disorders. Seek immediate medical evaluation if sudden onset.")
            else:
                recommendations.append("Minor mouth asymmetry. Monitor for changes, especially if sudden onset.")
        
        if metrics['jaw_horizontal_asymmetry'] > self.asymmetry_thresholds['jaw_asymmetry']:
            severity = 'moderate' if metrics['jaw_horizontal_asymmetry'] < 0.12 else 'severe'
            abnormalities.append({
                'feature': 'Jaw Alignment',
                'severity': severity,
                'value': metrics['jaw_horizontal_asymmetry'],
                'threshold': self.asymmetry_thresholds['jaw_asymmetry']
            })
            severity_scores.append(2 if severity == 'severe' else 1)
            recommendations.append("Jaw asymmetry may indicate TMJ disorders, dental malocclusion, or skeletal asymmetry. Consider consultation with an oral and maxillofacial surgeon or orthodontist.")
        
        if metrics['nose_deviation'] > self.asymmetry_thresholds['nose_asymmetry']:
            severity = 'moderate' if metrics['nose_deviation'] < 0.08 else 'severe'
            abnormalities.append({
                'feature': 'Nose Deviation',
                'severity': severity,
                'value': metrics['nose_deviation'],
                'threshold': self.asymmetry_thresholds['nose_asymmetry']
            })
            severity_scores.append(2 if severity == 'severe' else 1)
            recommendations.append("Nasal deviation detected. May be congenital or due to trauma. Consult an ENT specialist or plastic surgeon if causing breathing issues or significant cosmetic concern.")
        
        if metrics['overall_asymmetry_score'] > self.asymmetry_thresholds['overall_facial_asymmetry']:
            severity = 'moderate' if metrics['overall_asymmetry_score'] < 0.15 else 'severe'
            abnormalities.append({
                'feature': 'Overall Facial Asymmetry',
                'severity': severity,
                'value': metrics['overall_asymmetry_score'],
                'threshold': self.asymmetry_thresholds['overall_facial_asymmetry']
            })
            severity_scores.append(2 if severity == 'severe' else 1)
            if severity == 'severe':
                recommendations.append("Significant overall facial asymmetry detected. Consider comprehensive evaluation by a maxillofacial surgeon, neurologist, or geneticist to rule out underlying conditions.")
        
        # Determine overall assessment
        if not abnormalities:
            assessment = "No significant abnormalities detected. Facial symmetry is within normal range."
            overall_severity = "normal"
        elif max(severity_scores) >= 2:
            overall_severity = "severe"
            assessment = "Significant facial asymmetry detected. Multiple features show deviation from normal symmetry. Medical evaluation recommended."
        else:
            overall_severity = "moderate"
            assessment = "Moderate facial asymmetry detected. Some features show deviation from normal symmetry. Monitor and consider professional evaluation if concerns persist."
        
        # Add general recommendations
        if overall_severity != "normal":
            recommendations.append("Take photos periodically to track changes over time.")
            recommendations.append("If asymmetry is sudden or progressive, seek immediate medical attention.")
            recommendations.append("Consider factors such as sleeping position, dental issues, or recent trauma.")
        
        return {
            'assessment': assessment,
            'overall_severity': overall_severity,
            'abnormalities': abnormalities,
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat()
        }
    
    def process_frame(self, frame: np.ndarray) -> Tuple[Dict, Optional[np.ndarray]]:
        """
        Process a single frame and return analysis results.
        
        Args:
            frame: Input image frame
            
        Returns:
            Tuple of (analysis_results, annotated_frame)
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return {
                'error': 'No face detected. Please ensure your face is clearly visible.',
                'timestamp': datetime.now().isoformat()
            }, None
        
        # Get first face
        face_landmarks = results.multi_face_landmarks[0]
        h, w = frame.shape[:2]
        
        # Extract landmark coordinates
        coords = self.get_landmark_coordinates(face_landmarks, w, h)
        
        # Calculate asymmetry metrics
        metrics = self.calculate_asymmetry_metrics(coords, w)
        
        # Analyze for abnormalities
        analysis = self.analyze_abnormalities(metrics)
        analysis['metrics'] = metrics
        
        # Draw landmarks on frame
        annotated_frame = frame.copy()
        self.mp_drawing.draw_landmarks(
            annotated_frame,
            face_landmarks,
            self.mp_face_mesh.FACEMESH_CONTOURS,
            None,
            self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1)
        )
        
        # Draw midline
        midline_x, midline_y, midline_angle = self.calculate_facial_midline(coords)
        cv2.line(annotated_frame, 
                 (int(midline_x), int(coords['forehead_center'][1])),
                 (int(midline_x), int(coords['chin_center'][1])),
                 (255, 0, 0), 2)
        
        return analysis, annotated_frame


def main():
    """Main function to run the facial asymmetry analyzer."""
    print("=" * 60)
    print("Facial Asymmetry Analysis and Abnormality Detection System")
    print("=" * 60)
    print("\nIMPORTANT MEDICAL DISCLAIMER:")
    print("This tool is for informational purposes only and is not a substitute")
    print("for professional medical diagnosis. Always consult qualified healthcare")
    print("professionals for medical concerns.\n")
    print("=" * 60)
    
    analyzer = FacialAsymmetryAnalyzer()
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return
    
    print("\nInstructions:")
    print("- Position your face directly in front of the camera")
    print("- Keep your head straight and look forward")
    print("- Ensure good lighting")
    print("- Press 'SPACE' to capture and analyze")
    print("- Press 'q' to quit\n")
    
    analysis_results = None
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Process frame
        analysis, annotated_frame = analyzer.process_frame(frame)
        
        if annotated_frame is not None:
            # Display status
            if 'error' in analysis:
                cv2.putText(annotated_frame, analysis['error'], (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                cv2.putText(annotated_frame, "Face detected - Press SPACE to analyze", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('Facial Asymmetry Analyzer', annotated_frame)
        else:
            cv2.putText(frame, "No face detected", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.imshow('Facial Asymmetry Analyzer', frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord(' '):  # Spacebar to capture
            if analysis and 'error' not in analysis:
                analysis_results = analysis
                print("\n" + "=" * 60)
                print("ANALYSIS RESULTS")
                print("=" * 60)
                print(f"\nAssessment: {analysis['assessment']}")
                print(f"Overall Severity: {analysis['overall_severity'].upper()}")
                
                if analysis['abnormalities']:
                    print("\nDetected Abnormalities:")
                    for abn in analysis['abnormalities']:
                        print(f"  - {abn['feature']}: {abn['severity'].upper()} "
                              f"(Value: {abn['value']:.4f}, Threshold: {abn['threshold']:.4f})")
                
                print("\nRecommendations:")
                for i, rec in enumerate(analysis['recommendations'], 1):
                    print(f"  {i}. {rec}")
                
                print("\nDetailed Metrics:")
                for key, value in analysis['metrics'].items():
                    print(f"  {key}: {value:.4f}")
                
                # Save results to JSON file
                output_file = f"analysis_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(output_file, 'w') as f:
                    json.dump(analysis, f, indent=2)
                print(f"\nResults saved to: {output_file}")
                print("=" * 60 + "\n")
            else:
                print("\nError: Please ensure your face is clearly visible before analyzing.\n")
        
        elif key == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    if analysis_results:
        print("\nAnalysis complete. Thank you for using the Facial Asymmetry Analyzer.")


if __name__ == "__main__":
    main()
