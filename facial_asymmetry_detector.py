#!/usr/bin/env python3
"""
Facial Asymmetry Detection Program
This program uses computer vision to analyze facial asymmetry in real-time
and detect potential abnormalities.
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Tuple, Dict
import math


class FacialAsymmetryDetector:
    """Detects and analyzes facial asymmetry using MediaPipe Face Mesh."""
    
    def __init__(self):
        """Initialize the detector with MediaPipe Face Mesh."""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Initialize Face Mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Define key facial landmark indices for symmetry analysis
        # Left side landmarks
        self.left_eye_indices = [33, 160, 158, 133, 153, 144]
        self.left_eyebrow_indices = [46, 53, 52, 65, 55]
        self.left_cheek_indices = [117, 118, 101, 36, 205]
        self.left_mouth_indices = [61, 185, 40, 39, 37]
        
        # Right side landmarks
        self.right_eye_indices = [263, 387, 385, 362, 380, 373]
        self.right_eyebrow_indices = [276, 283, 282, 295, 285]
        self.right_cheek_indices = [346, 347, 330, 266, 425]
        self.right_mouth_indices = [291, 409, 270, 269, 267]
        
        # Center landmarks for reference
        self.center_indices = [1, 4, 5, 6, 168, 197, 195]  # Nose and face center
        
        # Thresholds for abnormality detection
        self.ASYMMETRY_THRESHOLD = 0.15  # 15% asymmetry is considered significant
        self.WARNING_THRESHOLD = 0.10    # 10% asymmetry triggers a warning
        
    def calculate_distance(self, point1: np.ndarray, point2: np.ndarray) -> float:
        """Calculate Euclidean distance between two points."""
        return np.linalg.norm(point1 - point2)
    
    def get_landmarks_array(self, landmarks, indices: List[int], 
                           image_width: int, image_height: int) -> np.ndarray:
        """Extract specific landmarks and convert to pixel coordinates."""
        points = []
        for idx in indices:
            landmark = landmarks[idx]
            x = landmark.x * image_width
            y = landmark.y * image_height
            points.append([x, y])
        return np.array(points)
    
    def calculate_center_line(self, landmarks, image_width: int, 
                             image_height: int) -> Tuple[np.ndarray, np.ndarray]:
        """Calculate the vertical center line of the face."""
        center_points = self.get_landmarks_array(
            landmarks, self.center_indices, image_width, image_height
        )
        
        # Fit a line through center points
        mean_x = np.mean(center_points[:, 0])
        
        # Top and bottom of face
        top_y = np.min(center_points[:, 1])
        bottom_y = np.max(center_points[:, 1])
        
        return np.array([mean_x, top_y]), np.array([mean_x, bottom_y])
    
    def mirror_points_across_line(self, points: np.ndarray, 
                                  center_x: float) -> np.ndarray:
        """Mirror points across a vertical line."""
        mirrored = points.copy()
        mirrored[:, 0] = 2 * center_x - points[:, 0]
        return mirrored
    
    def calculate_feature_asymmetry(self, left_points: np.ndarray, 
                                    right_points: np.ndarray,
                                    center_x: float) -> Dict[str, float]:
        """Calculate asymmetry metrics for a facial feature."""
        # Mirror right points to left side
        mirrored_right = self.mirror_points_across_line(right_points, center_x)
        
        # Calculate distances between corresponding points
        distances = []
        for left_pt, mirrored_right_pt in zip(left_points, mirrored_right):
            dist = self.calculate_distance(left_pt, mirrored_right_pt)
            distances.append(dist)
        
        # Calculate metrics
        mean_distance = np.mean(distances)
        max_distance = np.max(distances)
        std_distance = np.std(distances)
        
        # Calculate relative asymmetry (normalized by face width)
        face_width = abs(np.mean(right_points[:, 0]) - np.mean(left_points[:, 0]))
        relative_asymmetry = mean_distance / face_width if face_width > 0 else 0
        
        return {
            'mean_distance': mean_distance,
            'max_distance': max_distance,
            'std_distance': std_distance,
            'relative_asymmetry': relative_asymmetry
        }
    
    def analyze_asymmetry(self, landmarks, image_width: int, 
                         image_height: int) -> Dict[str, any]:
        """Perform comprehensive asymmetry analysis."""
        # Get center line
        center_top, center_bottom = self.calculate_center_line(
            landmarks, image_width, image_height
        )
        center_x = center_top[0]
        
        # Extract feature points
        left_eye = self.get_landmarks_array(
            landmarks, self.left_eye_indices, image_width, image_height
        )
        right_eye = self.get_landmarks_array(
            landmarks, self.right_eye_indices, image_width, image_height
        )
        left_eyebrow = self.get_landmarks_array(
            landmarks, self.left_eyebrow_indices, image_width, image_height
        )
        right_eyebrow = self.get_landmarks_array(
            landmarks, self.right_eyebrow_indices, image_width, image_height
        )
        left_cheek = self.get_landmarks_array(
            landmarks, self.left_cheek_indices, image_width, image_height
        )
        right_cheek = self.get_landmarks_array(
            landmarks, self.right_cheek_indices, image_width, image_height
        )
        left_mouth = self.get_landmarks_array(
            landmarks, self.left_mouth_indices, image_width, image_height
        )
        right_mouth = self.get_landmarks_array(
            landmarks, self.right_mouth_indices, image_width, image_height
        )
        
        # Calculate asymmetry for each feature
        eye_asymmetry = self.calculate_feature_asymmetry(
            left_eye, right_eye, center_x
        )
        eyebrow_asymmetry = self.calculate_feature_asymmetry(
            left_eyebrow, right_eyebrow, center_x
        )
        cheek_asymmetry = self.calculate_feature_asymmetry(
            left_cheek, right_cheek, center_x
        )
        mouth_asymmetry = self.calculate_feature_asymmetry(
            left_mouth, right_mouth, center_x
        )
        
        # Calculate overall asymmetry score
        overall_asymmetry = np.mean([
            eye_asymmetry['relative_asymmetry'],
            eyebrow_asymmetry['relative_asymmetry'],
            cheek_asymmetry['relative_asymmetry'],
            mouth_asymmetry['relative_asymmetry']
        ])
        
        # Determine if abnormality is detected
        abnormality_detected = overall_asymmetry > self.ASYMMETRY_THRESHOLD
        warning = overall_asymmetry > self.WARNING_THRESHOLD
        
        return {
            'overall_asymmetry': overall_asymmetry,
            'eye_asymmetry': eye_asymmetry['relative_asymmetry'],
            'eyebrow_asymmetry': eyebrow_asymmetry['relative_asymmetry'],
            'cheek_asymmetry': cheek_asymmetry['relative_asymmetry'],
            'mouth_asymmetry': mouth_asymmetry['relative_asymmetry'],
            'abnormality_detected': abnormality_detected,
            'warning': warning,
            'center_line': (center_top, center_bottom)
        }
    
    def draw_analysis_overlay(self, image: np.ndarray, 
                             analysis_results: Dict[str, any]) -> np.ndarray:
        """Draw analysis results on the image."""
        overlay = image.copy()
        height, width = image.shape[:2]
        
        # Draw center line
        center_top, center_bottom = analysis_results['center_line']
        cv2.line(overlay, 
                tuple(center_top.astype(int)), 
                tuple(center_bottom.astype(int)),
                (255, 255, 0), 2)
        
        # Create info panel
        panel_height = 280
        panel_width = 400
        panel_x = width - panel_width - 20
        panel_y = 20
        
        # Draw semi-transparent panel background
        overlay_rect = overlay[panel_y:panel_y+panel_height, 
                              panel_x:panel_x+panel_width]
        white_rect = np.ones_like(overlay_rect) * 255
        cv2.addWeighted(white_rect, 0.7, overlay_rect, 0.3, 0, overlay_rect)
        
        # Prepare text
        text_x = panel_x + 15
        text_y = panel_y + 30
        line_height = 30
        
        # Title
        cv2.putText(overlay, "Facial Asymmetry Analysis", 
                   (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7, (0, 0, 0), 2)
        text_y += line_height + 10
        
        # Overall score
        overall = analysis_results['overall_asymmetry'] * 100
        cv2.putText(overlay, f"Overall: {overall:.1f}%", 
                   (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (0, 0, 0), 2)
        text_y += line_height
        
        # Individual features
        features = [
            ('Eyes', analysis_results['eye_asymmetry']),
            ('Eyebrows', analysis_results['eyebrow_asymmetry']),
            ('Cheeks', analysis_results['cheek_asymmetry']),
            ('Mouth', analysis_results['mouth_asymmetry'])
        ]
        
        for feature_name, asymmetry in features:
            percentage = asymmetry * 100
            cv2.putText(overlay, f"{feature_name}: {percentage:.1f}%", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
            text_y += line_height - 5
        
        text_y += 10
        
        # Status
        if analysis_results['abnormality_detected']:
            status_text = "Status: ABNORMALITY DETECTED"
            status_color = (0, 0, 255)  # Red
            cv2.putText(overlay, status_text, 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, status_color, 2)
            text_y += line_height
            cv2.putText(overlay, "Recommendation: Consult a", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
            text_y += line_height - 5
            cv2.putText(overlay, "healthcare professional", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
        elif analysis_results['warning']:
            status_text = "Status: SLIGHT ASYMMETRY"
            status_color = (0, 165, 255)  # Orange
            cv2.putText(overlay, status_text, 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, status_color, 2)
            text_y += line_height
            cv2.putText(overlay, "Note: Some asymmetry is", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
            text_y += line_height - 5
            cv2.putText(overlay, "normal in human faces", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
        else:
            status_text = "Status: NORMAL SYMMETRY"
            status_color = (0, 255, 0)  # Green
            cv2.putText(overlay, status_text, 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, status_color, 2)
            text_y += line_height
            cv2.putText(overlay, "Face shows normal levels", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
            text_y += line_height - 5
            cv2.putText(overlay, "of symmetry", 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 0, 0), 1)
        
        return overlay
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict[str, any]]:
        """Process a single frame and return annotated frame with results."""
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.face_mesh.process(rgb_frame)
        
        analysis_results = None
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Draw face mesh (optional, light visualization)
                self.mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=self.mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles
                    .get_default_face_mesh_tesselation_style()
                )
                
                # Draw contours
                self.mp_drawing.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=self.mp_face_mesh.FACEMESH_CONTOURS,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=self.mp_drawing_styles
                    .get_default_face_mesh_contours_style()
                )
                
                # Perform asymmetry analysis
                height, width = frame.shape[:2]
                analysis_results = self.analyze_asymmetry(
                    face_landmarks.landmark, width, height
                )
                
                # Draw analysis overlay
                frame = self.draw_analysis_overlay(frame, analysis_results)
        else:
            # No face detected
            cv2.putText(frame, "No face detected", (50, 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        return frame, analysis_results
    
    def run(self, camera_index: int = 0):
        """Run the facial asymmetry detector with live camera feed."""
        # Open camera
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            print(f"Error: Could not open camera {camera_index}")
            return
        
        # Set camera properties for better quality
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("Facial Asymmetry Detector Started")
        print("Press 'q' to quit")
        print("Press 's' to save current frame")
        print("-" * 50)
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Error: Could not read frame")
                break
            
            # Process frame
            processed_frame, analysis_results = self.process_frame(frame)
            
            # Display frame
            cv2.imshow('Facial Asymmetry Detector', processed_frame)
            
            # Print results every 30 frames
            if analysis_results and frame_count % 30 == 0:
                print(f"\nFrame {frame_count}:")
                print(f"  Overall Asymmetry: {analysis_results['overall_asymmetry']*100:.2f}%")
                if analysis_results['abnormality_detected']:
                    print(f"  Status: ABNORMALITY DETECTED")
                elif analysis_results['warning']:
                    print(f"  Status: SLIGHT ASYMMETRY")
                else:
                    print(f"  Status: NORMAL")
            
            frame_count += 1
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                filename = f'asymmetry_analysis_{frame_count}.png'
                cv2.imwrite(filename, processed_frame)
                print(f"Saved frame to {filename}")
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        print("\nFacial Asymmetry Detector Stopped")
    
    def __del__(self):
        """Cleanup resources."""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()


def main():
    """Main function to run the facial asymmetry detector."""
    print("=" * 50)
    print("Facial Asymmetry Detection System")
    print("=" * 50)
    print("\nDISCLAIMER:")
    print("This tool is for educational and informational purposes only.")
    print("It is NOT a medical diagnostic tool and should NOT be used")
    print("for medical diagnosis or treatment decisions.")
    print("Always consult qualified healthcare professionals for")
    print("medical advice and diagnosis.")
    print("=" * 50)
    print("\nStarting detector...")
    
    # Create detector instance
    detector = FacialAsymmetryDetector()
    
    # Run the detector
    detector.run(camera_index=0)


if __name__ == "__main__":
    main()
