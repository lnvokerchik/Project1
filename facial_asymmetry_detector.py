#!/usr/bin/env python3
"""
Facial Asymmetry and Abnormality Detection System

This program uses a camera to capture video frames, detects faces,
analyzes facial symmetry, and determines if there are any abnormalities.
"""

import cv2
import numpy as np
import mediapipe as mp
from typing import Tuple, List, Optional
import math


class FacialAsymmetryDetector:
    """Detects facial asymmetry and abnormalities using facial landmarks."""
    
    def __init__(self):
        """Initialize the facial asymmetry detector."""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Key facial landmark indices for symmetry analysis
        # MediaPipe Face Mesh has 468 landmarks
        # Key points: left/right eye corners, nose tip, mouth corners, etc.
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        self.NOSE_TIP = 4
        self.LEFT_MOUTH = 61
        self.RIGHT_MOUTH = 291
        self.CHIN = 18
        self.FOREHEAD = 10
        
    def calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points."""
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def calculate_midpoint(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> Tuple[float, float]:
        """Calculate midpoint between two points."""
        return ((point1[0] + point2[0]) / 2, (point1[1] + point2[1]) / 2)
    
    def get_landmark_point(self, landmarks, index: int, image_shape: Tuple[int, int]) -> Tuple[float, float]:
        """Extract landmark point coordinates."""
        landmark = landmarks.landmark[index]
        x = landmark.x * image_shape[1]
        y = landmark.y * image_shape[0]
        return (x, y)
    
    def calculate_eye_asymmetry(self, landmarks, image_shape: Tuple[int, int]) -> float:
        """Calculate eye asymmetry score."""
        # Get eye corner points
        left_eye_left = self.get_landmark_point(landmarks, 33, image_shape)
        left_eye_right = self.get_landmark_point(landmarks, 133, image_shape)
        right_eye_left = self.get_landmark_point(landmarks, 362, image_shape)
        right_eye_right = self.get_landmark_point(landmarks, 263, image_shape)
        
        # Calculate eye widths
        left_eye_width = self.calculate_distance(left_eye_left, left_eye_right)
        right_eye_width = self.calculate_distance(right_eye_left, right_eye_right)
        
        # Calculate eye centers
        left_eye_center = self.calculate_midpoint(left_eye_left, left_eye_right)
        right_eye_center = self.calculate_midpoint(right_eye_left, right_eye_right)
        
        # Calculate vertical position difference
        vertical_diff = abs(left_eye_center[1] - right_eye_center[1])
        
        # Calculate width asymmetry
        width_asymmetry = abs(left_eye_width - right_eye_width) / max(left_eye_width, right_eye_width)
        
        # Normalize vertical difference by face width
        face_width = self.calculate_distance(left_eye_left, right_eye_right)
        vertical_asymmetry = vertical_diff / face_width if face_width > 0 else 0
        
        return (width_asymmetry + vertical_asymmetry) / 2
    
    def calculate_mouth_asymmetry(self, landmarks, image_shape: Tuple[int, int]) -> float:
        """Calculate mouth asymmetry score."""
        left_mouth = self.get_landmark_point(landmarks, 61, image_shape)
        right_mouth = self.get_landmark_point(landmarks, 291, image_shape)
        mouth_center_top = self.get_landmark_point(landmarks, 13, image_shape)
        mouth_center_bottom = self.get_landmark_point(landmarks, 14, image_shape)
        
        # Calculate mouth width
        mouth_width = self.calculate_distance(left_mouth, right_mouth)
        
        # Calculate mouth center
        mouth_center = self.calculate_midpoint(left_mouth, right_mouth)
        
        # Calculate vertical offset from ideal center
        ideal_center_y = (mouth_center_top[1] + mouth_center_bottom[1]) / 2
        vertical_offset = abs(mouth_center[1] - ideal_center_y)
        
        # Calculate horizontal offset (should be centered)
        face_left = self.get_landmark_point(landmarks, 234, image_shape)
        face_right = self.get_landmark_point(landmarks, 454, image_shape)
        face_center_x = (face_left[0] + face_right[0]) / 2
        horizontal_offset = abs(mouth_center[0] - face_center_x)
        
        # Normalize by face dimensions
        face_width = self.calculate_distance(face_left, face_right)
        mouth_height = self.calculate_distance(mouth_center_top, mouth_center_bottom)
        
        vertical_asymmetry = vertical_offset / mouth_height if mouth_height > 0 else 0
        horizontal_asymmetry = horizontal_offset / face_width if face_width > 0 else 0
        
        return (vertical_asymmetry + horizontal_asymmetry) / 2
    
    def calculate_nose_asymmetry(self, landmarks, image_shape: Tuple[int, int]) -> float:
        """Calculate nose asymmetry score."""
        nose_tip = self.get_landmark_point(landmarks, self.NOSE_TIP, image_shape)
        nose_bridge_top = self.get_landmark_point(landmarks, 6, image_shape)
        nose_left = self.get_landmark_point(landmarks, 131, image_shape)
        nose_right = self.get_landmark_point(landmarks, 360, image_shape)
        
        # Calculate face center
        face_left = self.get_landmark_point(landmarks, 234, image_shape)
        face_right = self.get_landmark_point(landmarks, 454, image_shape)
        face_center_x = (face_left[0] + face_right[0]) / 2
        
        # Calculate nose deviation from center
        nose_deviation = abs(nose_tip[0] - face_center_x)
        face_width = self.calculate_distance(face_left, face_right)
        
        # Calculate nose width asymmetry
        nose_left_dist = self.calculate_distance(nose_tip, nose_left)
        nose_right_dist = self.calculate_distance(nose_tip, nose_right)
        nose_width_asymmetry = abs(nose_left_dist - nose_right_dist) / max(nose_left_dist, nose_right_dist)
        
        # Normalize deviation
        horizontal_asymmetry = nose_deviation / face_width if face_width > 0 else 0
        
        return (horizontal_asymmetry + nose_width_asymmetry) / 2
    
    def calculate_overall_symmetry(self, landmarks, image_shape: Tuple[int, int]) -> dict:
        """Calculate overall facial symmetry metrics."""
        eye_asymmetry = self.calculate_eye_asymmetry(landmarks, image_shape)
        mouth_asymmetry = self.calculate_mouth_asymmetry(landmarks, image_shape)
        nose_asymmetry = self.calculate_nose_asymmetry(landmarks, image_shape)
        
        # Calculate overall symmetry score (lower is better)
        overall_asymmetry = (eye_asymmetry + mouth_asymmetry + nose_asymmetry) / 3
        
        return {
            'eye_asymmetry': eye_asymmetry,
            'mouth_asymmetry': mouth_asymmetry,
            'nose_asymmetry': nose_asymmetry,
            'overall_asymmetry': overall_asymmetry
        }
    
    def detect_abnormality(self, symmetry_metrics: dict) -> Tuple[bool, str]:
        """
        Determine if there are abnormalities based on symmetry metrics.
        
        Returns:
            (is_abnormal, reason)
        """
        # Thresholds for abnormality detection (can be adjusted based on medical standards)
        EYE_ASYMMETRY_THRESHOLD = 0.15  # 15% asymmetry
        MOUTH_ASYMMETRY_THRESHOLD = 0.20  # 20% asymmetry
        NOSE_ASYMMETRY_THRESHOLD = 0.15  # 15% asymmetry
        OVERALL_THRESHOLD = 0.18  # 18% overall asymmetry
        
        abnormalities = []
        
        if symmetry_metrics['eye_asymmetry'] > EYE_ASYMMETRY_THRESHOLD:
            abnormalities.append(f"Eye asymmetry ({symmetry_metrics['eye_asymmetry']*100:.1f}%)")
        
        if symmetry_metrics['mouth_asymmetry'] > MOUTH_ASYMMETRY_THRESHOLD:
            abnormalities.append(f"Mouth asymmetry ({symmetry_metrics['mouth_asymmetry']*100:.1f}%)")
        
        if symmetry_metrics['nose_asymmetry'] > NOSE_ASYMMETRY_THRESHOLD:
            abnormalities.append(f"Nose asymmetry ({symmetry_metrics['nose_asymmetry']*100:.1f}%)")
        
        if symmetry_metrics['overall_asymmetry'] > OVERALL_THRESHOLD:
            if not abnormalities:
                abnormalities.append(f"Overall asymmetry ({symmetry_metrics['overall_asymmetry']*100:.1f}%)")
        
        is_abnormal = len(abnormalities) > 0
        reason = "; ".join(abnormalities) if abnormalities else "Normal symmetry detected"
        
        return is_abnormal, reason
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[dict]]:
        """Process a single frame and return annotated frame with results."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        annotated_frame = frame.copy()
        symmetry_data = None
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Draw face mesh
                self.mp_drawing.draw_landmarks(
                    annotated_frame,
                    face_landmarks,
                    self.mp_face_mesh.FACEMESH_CONTOURS,
                    None,
                    self.mp_drawing_styles.get_default_face_mesh_contours_style()
                )
                
                # Calculate symmetry metrics
                symmetry_data = self.calculate_overall_symmetry(face_landmarks, frame.shape)
                
                # Detect abnormalities
                is_abnormal, reason = self.detect_abnormality(symmetry_data)
                
                # Display results on frame
                h, w = frame.shape[:2]
                y_offset = 30
                
                # Overall status
                status_color = (0, 0, 255) if is_abnormal else (0, 255, 0)
                status_text = "ABNORMALITY DETECTED" if is_abnormal else "NORMAL"
                cv2.putText(annotated_frame, status_text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
                
                # Symmetry scores
                y_offset += 30
                cv2.putText(annotated_frame, f"Overall Asymmetry: {symmetry_data['overall_asymmetry']*100:.1f}%",
                           (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                y_offset += 25
                cv2.putText(annotated_frame, f"Eye: {symmetry_data['eye_asymmetry']*100:.1f}% | "
                           f"Mouth: {symmetry_data['mouth_asymmetry']*100:.1f}% | "
                           f"Nose: {symmetry_data['nose_asymmetry']*100:.1f}%",
                           (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                
                # Reason
                y_offset += 25
                reason_lines = reason.split('; ')
                for line in reason_lines[:2]:  # Show first 2 reasons
                    cv2.putText(annotated_frame, line, (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
                    y_offset += 20
        
        return annotated_frame, symmetry_data


def main():
    """Main function to run the facial asymmetry detector."""
    print("Facial Asymmetry Detection System")
    print("=" * 50)
    print("Press 'q' to quit")
    print("Press 's' to save current frame")
    print("=" * 50)
    
    detector = FacialAsymmetryDetector()
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to capture frame")
                break
            
            # Process frame
            annotated_frame, symmetry_data = detector.process_frame(frame)
            
            # Display frame
            cv2.imshow('Facial Asymmetry Detection', annotated_frame)
            
            # Print results to console every 30 frames
            if symmetry_data and frame_count % 30 == 0:
                is_abnormal, reason = detector.detect_abnormality(symmetry_data)
                print(f"\nFrame {frame_count}:")
                print(f"  Status: {'ABNORMAL' if is_abnormal else 'NORMAL'}")
                print(f"  Overall Asymmetry: {symmetry_data['overall_asymmetry']*100:.2f}%")
                print(f"  Details: {reason}")
            
            frame_count += 1
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s') and symmetry_data:
                filename = f"asymmetry_analysis_{frame_count}.jpg"
                cv2.imwrite(filename, annotated_frame)
                print(f"\nFrame saved as {filename}")
                is_abnormal, reason = detector.detect_abnormality(symmetry_data)
                print(f"Analysis: {reason}")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("\nCamera released. Goodbye!")


if __name__ == "__main__":
    main()
