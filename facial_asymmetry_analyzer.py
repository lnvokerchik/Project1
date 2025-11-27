#!/usr/bin/env python3
"""
Facial Asymmetry and Abnormality Detection System
Uses camera to analyze facial features and detect abnormalities
"""

import cv2
import numpy as np
import dlib
import math
from typing import List, Tuple, Dict
import argparse
import sys


class FacialAsymmetryAnalyzer:
    """Analyzes facial asymmetry and detects abnormalities"""
    
    def __init__(self):
        """Initialize the analyzer with face detector and landmark predictor"""
        # Initialize dlib's face detector and landmark predictor
        self.detector = dlib.get_frontal_face_detector()
        
        # Try to load the shape predictor model
        try:
            self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        except:
            print("Warning: shape_predictor_68_face_landmarks.dat not found.")
            print("Please download it from: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
            print("Extract it and place it in the same directory as this script.")
            sys.exit(1)
    
    def get_landmarks(self, image: np.ndarray, face: dlib.rectangle) -> np.ndarray:
        """Extract facial landmarks from detected face"""
        landmarks = self.predictor(image, face)
        points = np.array([[p.x, p.y] for p in landmarks.parts()])
        return points
    
    def calculate_facial_midline(self, landmarks: np.ndarray) -> Tuple[float, float]:
        """Calculate the facial midline from landmarks"""
        # Use nose tip (30), chin (8), and forehead center (27)
        nose_tip = landmarks[30]
        chin = landmarks[8]
        forehead = landmarks[27]
        
        # Calculate midpoint between left and right face boundaries
        left_face = landmarks[0]  # Left face boundary
        right_face = landmarks[16]  # Right face boundary
        
        mid_x = (left_face[0] + right_face[0]) / 2
        mid_y = (left_face[1] + right_face[1]) / 2
        
        return mid_x, mid_y
    
    def calculate_distance(self, p1: np.ndarray, p2: np.ndarray) -> float:
        """Calculate Euclidean distance between two points"""
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    def calculate_asymmetry_metrics(self, landmarks: np.ndarray) -> Dict[str, float]:
        """Calculate various asymmetry metrics"""
        metrics = {}
        
        # Get facial midline
        mid_x, mid_y = self.calculate_facial_midline(landmarks)
        
        # Eye asymmetry
        left_eye_center = np.mean(landmarks[36:42], axis=0)  # Left eye landmarks
        right_eye_center = np.mean(landmarks[42:48], axis=0)  # Right eye landmarks
        
        left_eye_dist = abs(left_eye_center[0] - mid_x)
        right_eye_dist = abs(right_eye_center[0] - mid_x)
        eye_asymmetry = abs(left_eye_dist - right_eye_dist) / max(left_eye_dist, right_eye_dist) if max(left_eye_dist, right_eye_dist) > 0 else 0
        metrics['eye_asymmetry'] = eye_asymmetry
        
        # Eye size asymmetry
        left_eye_width = self.calculate_distance(landmarks[36], landmarks[39])
        right_eye_width = self.calculate_distance(landmarks[42], landmarks[45])
        eye_size_asymmetry = abs(left_eye_width - right_eye_width) / max(left_eye_width, right_eye_width) if max(left_eye_width, right_eye_width) > 0 else 0
        metrics['eye_size_asymmetry'] = eye_size_asymmetry
        
        # Eyebrow asymmetry
        left_eyebrow_center = np.mean(landmarks[17:22], axis=0)
        right_eyebrow_center = np.mean(landmarks[22:27], axis=0)
        left_eyebrow_dist = abs(left_eyebrow_center[0] - mid_x)
        right_eyebrow_dist = abs(right_eyebrow_center[0] - mid_x)
        eyebrow_asymmetry = abs(left_eyebrow_dist - right_eyebrow_dist) / max(left_eyebrow_dist, right_eyebrow_dist) if max(left_eyebrow_dist, right_eyebrow_dist) > 0 else 0
        metrics['eyebrow_asymmetry'] = eyebrow_asymmetry
        
        # Mouth asymmetry
        mouth_left = landmarks[48]
        mouth_right = landmarks[54]
        mouth_center = landmarks[51]
        left_mouth_dist = abs(mouth_left[0] - mid_x)
        right_mouth_dist = abs(mouth_right[0] - mid_x)
        mouth_asymmetry = abs(left_mouth_dist - right_mouth_dist) / max(left_mouth_dist, right_mouth_dist) if max(left_mouth_dist, right_mouth_dist) > 0 else 0
        metrics['mouth_asymmetry'] = mouth_asymmetry
        
        # Nose alignment
        nose_tip = landmarks[30]
        nose_base = landmarks[33]
        nose_deviation = abs(nose_tip[0] - mid_x) / self.calculate_distance(landmarks[0], landmarks[16]) if self.calculate_distance(landmarks[0], landmarks[16]) > 0 else 0
        metrics['nose_deviation'] = nose_deviation
        
        # Jaw asymmetry
        jaw_left = landmarks[0]
        jaw_right = landmarks[16]
        jaw_center = landmarks[8]
        left_jaw_dist = self.calculate_distance(jaw_left, jaw_center)
        right_jaw_dist = self.calculate_distance(jaw_right, jaw_center)
        jaw_asymmetry = abs(left_jaw_dist - right_jaw_dist) / max(left_jaw_dist, right_jaw_dist) if max(left_jaw_dist, right_jaw_dist) > 0 else 0
        metrics['jaw_asymmetry'] = jaw_asymmetry
        
        # Overall asymmetry score (weighted average)
        overall = (
            eye_asymmetry * 0.2 +
            eye_size_asymmetry * 0.15 +
            eyebrow_asymmetry * 0.1 +
            mouth_asymmetry * 0.2 +
            nose_deviation * 0.15 +
            jaw_asymmetry * 0.2
        )
        metrics['overall_asymmetry'] = overall
        
        return metrics
    
    def detect_abnormalities(self, metrics: Dict[str, float]) -> Tuple[bool, List[str]]:
        """Detect abnormalities based on asymmetry metrics"""
        abnormalities = []
        has_abnormality = False
        
        # Thresholds for abnormality detection (can be adjusted)
        thresholds = {
            'eye_asymmetry': 0.15,
            'eye_size_asymmetry': 0.20,
            'eyebrow_asymmetry': 0.15,
            'mouth_asymmetry': 0.15,
            'nose_deviation': 0.10,
            'jaw_asymmetry': 0.15,
            'overall_asymmetry': 0.12
        }
        
        if metrics['overall_asymmetry'] > thresholds['overall_asymmetry']:
            has_abnormality = True
            abnormalities.append(f"Overall facial asymmetry detected ({metrics['overall_asymmetry']:.2%})")
        
        if metrics['eye_asymmetry'] > thresholds['eye_asymmetry']:
            has_abnormality = True
            abnormalities.append(f"Eye position asymmetry ({metrics['eye_asymmetry']:.2%})")
        
        if metrics['eye_size_asymmetry'] > thresholds['eye_size_asymmetry']:
            has_abnormality = True
            abnormalities.append(f"Eye size asymmetry ({metrics['eye_size_asymmetry']:.2%})")
        
        if metrics['mouth_asymmetry'] > thresholds['mouth_asymmetry']:
            has_abnormality = True
            abnormalities.append(f"Mouth asymmetry ({metrics['mouth_asymmetry']:.2%})")
        
        if metrics['nose_deviation'] > thresholds['nose_deviation']:
            has_abnormality = True
            abnormalities.append(f"Nose deviation ({metrics['nose_deviation']:.2%})")
        
        if metrics['jaw_asymmetry'] > thresholds['jaw_asymmetry']:
            has_abnormality = True
            abnormalities.append(f"Jaw asymmetry ({metrics['jaw_asymmetry']:.2%})")
        
        return has_abnormality, abnormalities
    
    def draw_landmarks(self, image: np.ndarray, landmarks: np.ndarray) -> np.ndarray:
        """Draw facial landmarks on the image"""
        for point in landmarks:
            cv2.circle(image, tuple(point.astype(int)), 2, (0, 255, 0), -1)
        
        # Draw facial midline
        mid_x, mid_y = self.calculate_facial_midline(landmarks)
        h, w = image.shape[:2]
        cv2.line(image, (int(mid_x), 0), (int(mid_x), h), (255, 0, 0), 1)
        
        return image
    
    def analyze_frame(self, frame: np.ndarray) -> Tuple[bool, Dict[str, float], List[str], np.ndarray]:
        """Analyze a single frame for facial asymmetry"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector(gray)
        
        if len(faces) == 0:
            return False, {}, ["No face detected"], frame
        
        # Use the first detected face
        face = faces[0]
        landmarks = self.get_landmarks(gray, face)
        
        # Calculate asymmetry metrics
        metrics = self.calculate_asymmetry_metrics(landmarks)
        
        # Detect abnormalities
        has_abnormality, abnormalities = self.detect_abnormalities(metrics)
        
        # Draw landmarks on frame
        frame = self.draw_landmarks(frame.copy(), landmarks)
        
        # Draw face rectangle
        x, y, w, h = face.left(), face.top(), face.width(), face.height()
        color = (0, 0, 255) if has_abnormality else (0, 255, 0)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        return has_abnormality, metrics, abnormalities, frame


def main():
    """Main function to run the facial asymmetry analyzer"""
    parser = argparse.ArgumentParser(description='Facial Asymmetry and Abnormality Detection')
    parser.add_argument('--camera', type=int, default=0, help='Camera index (default: 0)')
    parser.add_argument('--save', action='store_true', help='Save analysis results to file')
    args = parser.parse_args()
    
    print("Initializing Facial Asymmetry Analyzer...")
    analyzer = FacialAsymmetryAnalyzer()
    
    print("Starting camera...")
    cap = cv2.VideoCapture(args.camera)
    
    if not cap.isOpened():
        print(f"Error: Could not open camera {args.camera}")
        return
    
    print("\nControls:")
    print("  - Press 'q' to quit")
    print("  - Press 's' to save current frame analysis")
    print("  - Press 'c' to capture and analyze current frame")
    print("\nStarting analysis...")
    
    frame_count = 0
    saved_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame")
            break
        
        # Analyze frame
        has_abnormality, metrics, abnormalities, analyzed_frame = analyzer.analyze_frame(frame)
        
        # Display results
        y_offset = 30
        cv2.putText(analyzed_frame, "Facial Asymmetry Analysis", (10, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        y_offset += 30
        status = "ABNORMALITY DETECTED" if has_abnormality else "NORMAL"
        color = (0, 0, 255) if has_abnormality else (0, 255, 0)
        cv2.putText(analyzed_frame, f"Status: {status}", (10, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        y_offset += 25
        cv2.putText(analyzed_frame, f"Overall Asymmetry: {metrics.get('overall_asymmetry', 0):.2%}",
                   (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Display abnormalities
        if abnormalities:
            y_offset += 25
            cv2.putText(analyzed_frame, "Abnormalities:", (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
            for i, abnormality in enumerate(abnormalities[:3]):  # Show first 3
                y_offset += 20
                cv2.putText(analyzed_frame, f"  - {abnormality}", (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
        
        cv2.imshow('Facial Asymmetry Analyzer', analyzed_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # Save current analysis
            filename = f"analysis_{saved_count:04d}.jpg"
            cv2.imwrite(filename, analyzed_frame)
            print(f"Saved analysis to {filename}")
            
            # Save metrics to text file
            with open(f"metrics_{saved_count:04d}.txt", 'w') as f:
                f.write("Facial Asymmetry Analysis Results\n")
                f.write("=" * 40 + "\n\n")
                f.write(f"Status: {'ABNORMALITY DETECTED' if has_abnormality else 'NORMAL'}\n\n")
                f.write("Metrics:\n")
                for key, value in metrics.items():
                    f.write(f"  {key}: {value:.4f} ({value:.2%})\n")
                f.write("\nAbnormalities:\n")
                if abnormalities:
                    for ab in abnormalities:
                        f.write(f"  - {ab}\n")
                else:
                    f.write("  None detected\n")
            
            saved_count += 1
        elif key == ord('c'):
            # Print current analysis to console
            print("\n" + "=" * 50)
            print(f"Frame {frame_count} Analysis:")
            print(f"Status: {'ABNORMALITY DETECTED' if has_abnormality else 'NORMAL'}")
            print("\nMetrics:")
            for key, value in metrics.items():
                print(f"  {key}: {value:.4f} ({value:.2%})")
            print("\nAbnormalities:")
            if abnormalities:
                for ab in abnormalities:
                    print(f"  - {ab}")
            else:
                print("  None detected")
            print("=" * 50 + "\n")
        
        frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    print("\nAnalysis complete. Thank you for using Facial Asymmetry Analyzer!")


if __name__ == "__main__":
    main()
