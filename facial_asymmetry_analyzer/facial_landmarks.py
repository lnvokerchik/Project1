"""
Facial Landmarks Detection Module

Uses MediaPipe Face Mesh for 468-point facial landmark detection.
Based on scientific methodology from Farkas LG (1994) "Anthropometry of the Head and Face"
and Google's MediaPipe framework (Lugaresi et al., 2019).
"""

import cv2
import numpy as np
import mediapipe as mp
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class FacialLandmarks:
    """Container for facial landmark data."""
    raw_landmarks: np.ndarray  # Shape: (468, 3)
    image_width: int
    image_height: int
    
    # Key anatomical landmark groups (indices based on MediaPipe Face Mesh)
    # Reference: MediaPipe Face Mesh documentation
    LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144, 163, 7]
    RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380, 390, 249]
    
    LEFT_EYEBROW_INDICES = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
    RIGHT_EYEBROW_INDICES = [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
    
    LEFT_EYE_OUTER = 33
    LEFT_EYE_INNER = 133
    RIGHT_EYE_INNER = 362
    RIGHT_EYE_OUTER = 263
    
    LEFT_EYE_TOP = 159
    LEFT_EYE_BOTTOM = 145
    RIGHT_EYE_TOP = 386
    RIGHT_EYE_BOTTOM = 374
    
    NOSE_TIP = 1
    NOSE_BRIDGE = 6
    NOSE_LEFT = 129
    NOSE_RIGHT = 358
    
    MOUTH_LEFT = 61
    MOUTH_RIGHT = 291
    MOUTH_TOP = 13
    MOUTH_BOTTOM = 14
    
    LEFT_CHEEK = 234
    RIGHT_CHEEK = 454
    
    CHIN = 152
    FOREHEAD_CENTER = 10
    
    LEFT_JAW = 172
    RIGHT_JAW = 397
    
    LEFT_TEMPLE = 127
    RIGHT_TEMPLE = 356
    
    def get_point(self, index: int) -> Tuple[float, float, float]:
        """Get normalized 3D coordinates for a landmark index."""
        return tuple(self.raw_landmarks[index])
    
    def get_pixel_point(self, index: int) -> Tuple[int, int]:
        """Get pixel coordinates for a landmark index."""
        x, y, z = self.raw_landmarks[index]
        return (int(x * self.image_width), int(y * self.image_height))


class FaceLandmarkDetector:
    """
    Detects facial landmarks using MediaPipe Face Mesh.
    
    Provides 468 facial landmarks for detailed asymmetry analysis.
    Based on: Lugaresi C, et al. (2019). "MediaPipe: A Framework for 
    Building Perception Pipelines."
    """
    
    def __init__(self, 
                 static_image_mode: bool = False,
                 max_num_faces: int = 1,
                 refine_landmarks: bool = True,
                 min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5):
        """
        Initialize the face landmark detector.
        
        Args:
            static_image_mode: If True, treats each image independently
            max_num_faces: Maximum number of faces to detect
            refine_landmarks: Whether to refine landmarks around eyes and lips
            min_detection_confidence: Minimum confidence for face detection
            min_tracking_confidence: Minimum confidence for landmark tracking
        """
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=static_image_mode,
            max_num_faces=max_num_faces,
            refine_landmarks=refine_landmarks,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
    
    def detect(self, image: np.ndarray) -> Optional[FacialLandmarks]:
        """
        Detect facial landmarks in an image.
        
        Args:
            image: BGR image from OpenCV (numpy array)
            
        Returns:
            FacialLandmarks object if face detected, None otherwise
        """
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Process the image
        results = self.face_mesh.process(rgb_image)
        
        if not results.multi_face_landmarks:
            return None
        
        # Get the first face's landmarks
        face_landmarks = results.multi_face_landmarks[0]
        
        # Convert to numpy array
        landmarks_array = np.array([
            [lm.x, lm.y, lm.z] for lm in face_landmarks.landmark
        ])
        
        return FacialLandmarks(
            raw_landmarks=landmarks_array,
            image_width=image.shape[1],
            image_height=image.shape[0]
        )
    
    def draw_landmarks(self, 
                       image: np.ndarray, 
                       landmarks: FacialLandmarks,
                       draw_mesh: bool = True,
                       draw_contours: bool = True,
                       draw_key_points: bool = True) -> np.ndarray:
        """
        Draw facial landmarks on an image.
        
        Args:
            image: BGR image
            landmarks: FacialLandmarks object
            draw_mesh: Whether to draw the full face mesh
            draw_contours: Whether to draw face contours
            draw_key_points: Whether to draw key measurement points
            
        Returns:
            Image with landmarks drawn
        """
        output = image.copy()
        h, w = image.shape[:2]
        
        if draw_mesh:
            # Draw connections between landmarks
            for connection in self.mp_face_mesh.FACEMESH_TESSELATION:
                start_idx, end_idx = connection
                start = landmarks.get_pixel_point(start_idx)
                end = landmarks.get_pixel_point(end_idx)
                cv2.line(output, start, end, (50, 50, 50), 1)
        
        if draw_contours:
            # Draw face oval
            for connection in self.mp_face_mesh.FACEMESH_FACE_OVAL:
                start_idx, end_idx = connection
                start = landmarks.get_pixel_point(start_idx)
                end = landmarks.get_pixel_point(end_idx)
                cv2.line(output, start, end, (0, 200, 200), 2)
            
            # Draw eye contours
            for connection in self.mp_face_mesh.FACEMESH_LEFT_EYE:
                start_idx, end_idx = connection
                start = landmarks.get_pixel_point(start_idx)
                end = landmarks.get_pixel_point(end_idx)
                cv2.line(output, start, end, (0, 255, 0), 1)
            
            for connection in self.mp_face_mesh.FACEMESH_RIGHT_EYE:
                start_idx, end_idx = connection
                start = landmarks.get_pixel_point(start_idx)
                end = landmarks.get_pixel_point(end_idx)
                cv2.line(output, start, end, (0, 255, 0), 1)
            
            # Draw lip contours
            for connection in self.mp_face_mesh.FACEMESH_LIPS:
                start_idx, end_idx = connection
                start = landmarks.get_pixel_point(start_idx)
                end = landmarks.get_pixel_point(end_idx)
                cv2.line(output, start, end, (255, 0, 255), 1)
        
        if draw_key_points:
            # Draw key anatomical points used for measurements
            key_points = [
                (landmarks.NOSE_TIP, (0, 255, 255)),
                (landmarks.CHIN, (255, 255, 0)),
                (landmarks.FOREHEAD_CENTER, (255, 255, 0)),
                (landmarks.LEFT_EYE_OUTER, (255, 0, 0)),
                (landmarks.RIGHT_EYE_OUTER, (0, 0, 255)),
                (landmarks.LEFT_EYE_INNER, (255, 100, 100)),
                (landmarks.RIGHT_EYE_INNER, (100, 100, 255)),
                (landmarks.MOUTH_LEFT, (0, 255, 0)),
                (landmarks.MOUTH_RIGHT, (0, 255, 0)),
                (landmarks.LEFT_JAW, (200, 200, 0)),
                (landmarks.RIGHT_JAW, (200, 200, 0)),
            ]
            
            for idx, color in key_points:
                point = landmarks.get_pixel_point(idx)
                cv2.circle(output, point, 4, color, -1)
                cv2.circle(output, point, 6, (255, 255, 255), 1)
        
        return output
    
    def get_midline_points(self, landmarks: FacialLandmarks) -> List[Tuple[int, int]]:
        """
        Get points along the facial midline for symmetry analysis.
        
        Returns list of pixel coordinates along the facial midline.
        """
        midline_indices = [
            landmarks.FOREHEAD_CENTER,
            landmarks.NOSE_BRIDGE,
            landmarks.NOSE_TIP,
            landmarks.CHIN
        ]
        
        return [landmarks.get_pixel_point(idx) for idx in midline_indices]
    
    def close(self):
        """Release resources."""
        self.face_mesh.close()


class CameraCapture:
    """Handles camera capture for real-time analysis."""
    
    def __init__(self, camera_index: int = 0):
        """
        Initialize camera capture.
        
        Args:
            camera_index: Index of the camera to use (0 for default)
        """
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    def read_frame(self) -> Optional[np.ndarray]:
        """
        Read a single frame from the camera.
        
        Returns:
            BGR image if successful, None otherwise
        """
        ret, frame = self.cap.read()
        if ret:
            return frame
        return None
    
    def is_opened(self) -> bool:
        """Check if camera is opened."""
        return self.cap.isOpened()
    
    def release(self):
        """Release the camera."""
        self.cap.release()


def calculate_euclidean_distance(p1: Tuple[float, float, float], 
                                   p2: Tuple[float, float, float]) -> float:
    """
    Calculate 3D Euclidean distance between two points.
    
    Based on: Zelditch ML, et al. (2012). "Geometric Morphometrics for 
    Biologists: A Primer."
    """
    return np.sqrt(sum((a - b) ** 2 for a, b in zip(p1, p2)))


def calculate_2d_distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
    """Calculate 2D Euclidean distance between two points."""
    return np.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)
