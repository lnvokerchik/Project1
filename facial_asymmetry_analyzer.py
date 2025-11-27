"""
Facial Asymmetry Analysis and Abnormality Detection System

This program uses facial landmark detection to analyze facial asymmetry
and provide medically-informed recommendations.

IMPORTANT DISCLAIMER:
This tool is for educational and informational purposes only.
It is NOT a substitute for professional medical diagnosis or treatment.
Always consult with qualified healthcare professionals for medical concerns.
"""

import cv2
import mediapipe as mp
import numpy as np
from scipy.spatial import distance
from datetime import datetime
import json
import os
from typing import Dict, List, Tuple, Optional

# Try to import OpenAI for AI recommendations (optional)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("OpenAI not available. Using rule-based recommendations.")


class FacialAsymmetryAnalyzer:
    """
    Analyzes facial asymmetry using MediaPipe facial landmarks
    and provides medically-informed analysis.
    """
    
    def __init__(self, use_ai: bool = False, api_key: Optional[str] = None):
        """
        Initialize the facial analyzer.
        
        Args:
            use_ai: Whether to use OpenAI API for recommendations
            api_key: OpenAI API key (optional, can also use OPENAI_API_KEY env var)
        """
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.use_ai = use_ai and OPENAI_AVAILABLE
        if self.use_ai:
            self.openai_client = OpenAI(api_key=api_key or os.getenv('OPENAI_API_KEY'))
        
        # Key facial landmark indices (MediaPipe 468 landmarks)
        # Based on medical facial analysis research
        self.landmark_indices = {
            'left_eye': [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
            'right_eye': [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398],
            'nose_tip': [4],
            'nose_bridge': [6, 51, 48, 115, 131, 134, 102, 49, 220, 305, 290, 305],
            'mouth': [61, 146, 91, 181, 84, 17, 314, 405, 320, 307, 375, 321, 308, 324, 318],
            'jaw': [172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288, 361, 323],
            'left_eyebrow': [70, 63, 105, 66, 107],
            'right_eyebrow': [336, 296, 334, 293, 300],
            'face_oval': [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
        }
        
        # Symmetry reference points (left-right pairs)
        self.symmetry_pairs = [
            (33, 263),   # Left eye corner - Right eye corner
            (61, 291),   # Left mouth corner - Right mouth corner
            (172, 397),  # Left jaw - Right jaw
            (70, 300),   # Left eyebrow - Right eyebrow
            (159, 386),  # Left eye center - Right eye center
        ]
    
    def calculate_distance(self, point1: Tuple[float, float], 
                          point2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points."""
        return distance.euclidean(point1, point2)
    
    def calculate_angle(self, point1: Tuple[float, float], 
                       point2: Tuple[float, float], 
                       point3: Tuple[float, float]) -> float:
        """Calculate angle between three points."""
        a = np.array(point1)
        b = np.array(point2)
        c = np.array(point3)
        
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        if angle > 180.0:
            angle = 360 - angle
        
        return angle
    
    def get_landmark_coords(self, landmarks, image_shape: Tuple[int, int]) -> Dict[int, Tuple[float, float]]:
        """Convert normalized landmarks to pixel coordinates."""
        h, w = image_shape[:2]
        coords = {}
        for idx, landmark in enumerate(landmarks.landmark):
            coords[idx] = (landmark.x * w, landmark.y * h)
        return coords
    
    def analyze_eye_asymmetry(self, coords: Dict[int, Tuple[float, float]]) -> Dict:
        """Analyze eye symmetry and size differences."""
        left_eye_points = [coords[i] for i in self.landmark_indices['left_eye'] if i in coords]
        right_eye_points = [coords[i] for i in self.landmark_indices['right_eye'] if i in coords]
        
        if not left_eye_points or not right_eye_points:
            return {'error': 'Eyes not detected'}
        
        # Calculate eye width and height
        left_eye_width = max(p[0] for p in left_eye_points) - min(p[0] for p in left_eye_points)
        left_eye_height = max(p[1] for p in left_eye_points) - min(p[1] for p in left_eye_points)
        right_eye_width = max(p[0] for p in right_eye_points) - min(p[0] for p in right_eye_points)
        right_eye_height = max(p[1] for p in right_eye_points) - min(p[1] for p in right_eye_points)
        
        # Calculate asymmetry percentage
        width_diff = abs(left_eye_width - right_eye_width) / max(left_eye_width, right_eye_width) * 100
        height_diff = abs(left_eye_height - right_eye_height) / max(left_eye_height, right_eye_height) * 100
        
        # Calculate eye position (vertical alignment)
        left_eye_center_y = sum(p[1] for p in left_eye_points) / len(left_eye_points)
        right_eye_center_y = sum(p[1] for p in right_eye_points) / len(right_eye_points)
        vertical_diff = abs(left_eye_center_y - right_eye_center_y)
        
        return {
            'left_eye_size': (left_eye_width, left_eye_height),
            'right_eye_size': (right_eye_width, right_eye_height),
            'width_asymmetry': width_diff,
            'height_asymmetry': height_diff,
            'vertical_alignment_diff': vertical_diff,
            'severity': self._classify_severity(width_diff, height_diff, vertical_diff)
        }
    
    def analyze_facial_symmetry(self, coords: Dict[int, Tuple[float, float]]) -> Dict:
        """Analyze overall facial symmetry using key points."""
        if not coords:
            return {'error': 'No landmarks detected'}
        
        # Find face center (vertical line through nose)
        nose_tip = coords.get(4)
        nose_bridge = coords.get(6)
        
        if not nose_tip or not nose_bridge:
            return {'error': 'Nose not detected'}
        
        # Calculate midline
        face_center_x = (nose_tip[0] + nose_bridge[0]) / 2
        
        asymmetry_scores = []
        asymmetry_details = []
        
        # Analyze symmetry pairs
        for left_idx, right_idx in self.symmetry_pairs:
            left_point = coords.get(left_idx)
            right_point = coords.get(right_idx)
            
            if left_point and right_point:
                # Distance from midline
                left_dist = abs(left_point[0] - face_center_x)
                right_dist = abs(right_point[0] - face_center_x)
                
                # Asymmetry score (0-100, where 0 is perfect symmetry)
                if left_dist + right_dist > 0:
                    asymmetry = abs(left_dist - right_dist) / (left_dist + right_dist) * 100
                    asymmetry_scores.append(asymmetry)
                    asymmetry_details.append({
                        'pair': (left_idx, right_idx),
                        'asymmetry_percentage': asymmetry,
                        'left_distance': left_dist,
                        'right_distance': right_dist
                    })
        
        avg_asymmetry = np.mean(asymmetry_scores) if asymmetry_scores else 0
        
        return {
            'average_asymmetry': avg_asymmetry,
            'max_asymmetry': max(asymmetry_scores) if asymmetry_scores else 0,
            'details': asymmetry_details,
            'severity': self._classify_severity(avg_asymmetry, 0, 0)
        }
    
    def analyze_mouth_symmetry(self, coords: Dict[int, Tuple[float, float]]) -> Dict:
        """Analyze mouth symmetry and alignment."""
        mouth_points = [coords[i] for i in self.landmark_indices['mouth'] if i in coords]
        
        if not mouth_points:
            return {'error': 'Mouth not detected'}
        
        # Mouth corners
        left_corner = coords.get(61)
        right_corner = coords.get(291)
        
        if not left_corner or not right_corner:
            return {'error': 'Mouth corners not detected'}
        
        # Calculate mouth width
        mouth_width = self.calculate_distance(left_corner, right_corner)
        
        # Calculate mouth angle (should be horizontal in symmetric face)
        mouth_center_y = (left_corner[1] + right_corner[1]) / 2
        angle_deviation = abs(left_corner[1] - right_corner[1])
        
        # Mouth opening analysis
        top_lip = min(p[1] for p in mouth_points)
        bottom_lip = max(p[1] for p in mouth_points)
        mouth_height = bottom_lip - top_lip
        
        return {
            'mouth_width': mouth_width,
            'mouth_height': mouth_height,
            'corner_alignment_diff': angle_deviation,
            'severity': self._classify_severity(angle_deviation, 0, 0)
        }
    
    def analyze_nose_alignment(self, coords: Dict[int, Tuple[float, float]]) -> Dict:
        """Analyze nose alignment and deviation."""
        nose_tip = coords.get(4)
        nose_bridge = coords.get(6)
        
        if not nose_tip or not nose_bridge:
            return {'error': 'Nose not detected'}
        
        # Calculate nose deviation from vertical
        face_center_x = nose_bridge[0]
        nose_deviation = abs(nose_tip[0] - face_center_x)
        
        # Nose angle
        nose_angle = self.calculate_angle(
            (face_center_x, nose_bridge[1] - 50),  # Reference point above
            nose_bridge,
            nose_tip
        )
        
        return {
            'nose_deviation': nose_deviation,
            'nose_angle': nose_angle,
            'deviation_from_vertical': abs(90 - nose_angle),
            'severity': self._classify_severity(nose_deviation, abs(90 - nose_angle), 0)
        }
    
    def _classify_severity(self, *metrics) -> str:
        """Classify severity based on asymmetry metrics."""
        max_metric = max(metrics) if metrics else 0
        
        if max_metric < 2:
            return 'Normal'
        elif max_metric < 5:
            return 'Mild'
        elif max_metric < 10:
            return 'Moderate'
        else:
            return 'Significant'
    
    def generate_medical_recommendations(self, analysis_results: Dict) -> List[str]:
        """Generate medically-informed recommendations based on analysis."""
        recommendations = []
        
        # Overall assessment
        overall_severity = analysis_results.get('overall_severity', 'Normal')
        
        if overall_severity == 'Normal':
            recommendations.append(
                "✓ Facial symmetry appears within normal range. "
                "Minor asymmetries are common and typically not concerning."
            )
        elif overall_severity == 'Mild':
            recommendations.append(
                "⚠ Mild facial asymmetry detected. This is often normal variation. "
                "Monitor if you notice any changes over time."
            )
        elif overall_severity == 'Moderate':
            recommendations.append(
                "⚠ Moderate facial asymmetry detected. "
                "Consider consulting with a healthcare professional if: "
                "- The asymmetry is new or has changed recently "
                "- You experience associated symptoms (pain, numbness, vision changes) "
                "- It affects your daily function"
            )
        else:  # Significant
            recommendations.append(
                "⚠ Significant facial asymmetry detected. "
                "It is recommended to consult with a healthcare professional, particularly: "
                "- A primary care physician for initial evaluation "
                "- An oral and maxillofacial surgeon if related to jaw/bite issues "
                "- A plastic surgeon or facial specialist if cosmetic concerns "
                "- A neurologist if associated with neurological symptoms"
            )
        
        # Specific recommendations based on findings
        eye_analysis = analysis_results.get('eye_analysis', {})
        if eye_analysis.get('severity') in ['Moderate', 'Significant']:
            recommendations.append(
                "👁 Eye asymmetry detected: Consider evaluation by an ophthalmologist "
                "or optometrist, especially if accompanied by vision changes, double vision, "
                "or drooping eyelids (ptosis)."
            )
        
        mouth_analysis = analysis_results.get('mouth_analysis', {})
        if mouth_analysis.get('severity') in ['Moderate', 'Significant']:
            recommendations.append(
                "👄 Mouth asymmetry detected: If associated with difficulty speaking, "
                "chewing, or facial weakness, consult a healthcare provider. "
                "May indicate dental, jaw, or neurological concerns."
            )
        
        nose_analysis = analysis_results.get('nose_analysis', {})
        if nose_analysis.get('severity') in ['Moderate', 'Significant']:
            recommendations.append(
                "👃 Nose deviation detected: If causing breathing difficulties or "
                "recent onset, consider evaluation by an ENT specialist or plastic surgeon."
            )
        
        # General recommendations
        recommendations.append(
            "📋 General advice: "
            "- Document any changes with photos over time "
            "- Note any associated symptoms (pain, numbness, weakness, vision changes) "
            "- Maintain regular dental and medical checkups "
            "- This analysis is not a substitute for professional medical evaluation"
        )
        
        return recommendations
    
    def generate_ai_recommendations(self, analysis_results: Dict) -> str:
        """Generate AI-powered recommendations using OpenAI."""
        if not self.use_ai:
            return ""
        
        prompt = f"""You are a medical information assistant. Based on the following facial asymmetry analysis results, provide professional, medically-accurate recommendations. Be conservative and always emphasize consulting healthcare professionals.

Analysis Results:
{json.dumps(analysis_results, indent=2)}

Provide recommendations in a clear, professional manner. Include:
1. Interpretation of findings
2. When to seek medical attention
3. Types of specialists to consider
4. Important warning signs to watch for

Always emphasize that this is not a medical diagnosis and professional evaluation is essential."""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful medical information assistant. Provide accurate, conservative medical guidance. Always emphasize consulting healthcare professionals."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"AI recommendation error: {e}")
            return ""
    
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """Perform complete facial analysis on a frame."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return {'error': 'No face detected'}
        
        landmarks = results.multi_face_landmarks[0]
        coords = self.get_landmark_coords(landmarks, frame.shape)
        
        # Perform all analyses
        eye_analysis = self.analyze_eye_asymmetry(coords)
        facial_symmetry = self.analyze_facial_symmetry(coords)
        mouth_analysis = self.analyze_mouth_symmetry(coords)
        nose_analysis = self.analyze_nose_alignment(coords)
        
        # Determine overall severity
        severities = [
            eye_analysis.get('severity', 'Normal'),
            facial_symmetry.get('severity', 'Normal'),
            mouth_analysis.get('severity', 'Normal'),
            nose_analysis.get('severity', 'Normal')
        ]
        
        severity_levels = {'Normal': 0, 'Mild': 1, 'Moderate': 2, 'Significant': 3}
        max_severity = max(severity_levels.get(s, 0) for s in severities)
        overall_severity = [k for k, v in severity_levels.items() if v == max_severity][0]
        
        analysis_results = {
            'timestamp': datetime.now().isoformat(),
            'eye_analysis': eye_analysis,
            'facial_symmetry': facial_symmetry,
            'mouth_analysis': mouth_analysis,
            'nose_analysis': nose_analysis,
            'overall_severity': overall_severity,
            'landmarks_detected': len(coords)
        }
        
        return analysis_results
    
    def save_analysis_report(self, analysis_results: Dict, output_file: str = "facial_analysis_report.txt"):
        """Save analysis results and recommendations to a file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("FACIAL ASYMMETRY ANALYSIS REPORT\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Analysis Date: {analysis_results.get('timestamp', 'N/A')}\n\n")
            
            f.write("IMPORTANT DISCLAIMER:\n")
            f.write("-" * 80 + "\n")
            f.write("This analysis is for educational and informational purposes only.\n")
            f.write("It is NOT a substitute for professional medical diagnosis or treatment.\n")
            f.write("Always consult with qualified healthcare professionals for medical concerns.\n\n")
            
            f.write("ANALYSIS RESULTS:\n")
            f.write("-" * 80 + "\n")
            
            # Overall severity
            f.write(f"Overall Assessment: {analysis_results.get('overall_severity', 'Unknown')}\n\n")
            
            # Eye analysis
            eye_analysis = analysis_results.get('eye_analysis', {})
            if 'error' not in eye_analysis:
                f.write("Eye Analysis:\n")
                f.write(f"  - Width Asymmetry: {eye_analysis.get('width_asymmetry', 0):.2f}%\n")
                f.write(f"  - Height Asymmetry: {eye_analysis.get('height_asymmetry', 0):.2f}%\n")
                f.write(f"  - Vertical Alignment Difference: {eye_analysis.get('vertical_alignment_diff', 0):.2f} pixels\n")
                f.write(f"  - Severity: {eye_analysis.get('severity', 'Unknown')}\n\n")
            
            # Facial symmetry
            facial_symmetry = analysis_results.get('facial_symmetry', {})
            if 'error' not in facial_symmetry:
                f.write("Facial Symmetry Analysis:\n")
                f.write(f"  - Average Asymmetry: {facial_symmetry.get('average_asymmetry', 0):.2f}%\n")
                f.write(f"  - Maximum Asymmetry: {facial_symmetry.get('max_asymmetry', 0):.2f}%\n")
                f.write(f"  - Severity: {facial_symmetry.get('severity', 'Unknown')}\n\n")
            
            # Mouth analysis
            mouth_analysis = analysis_results.get('mouth_analysis', {})
            if 'error' not in mouth_analysis:
                f.write("Mouth Analysis:\n")
                f.write(f"  - Corner Alignment Difference: {mouth_analysis.get('corner_alignment_diff', 0):.2f} pixels\n")
                f.write(f"  - Severity: {mouth_analysis.get('severity', 'Unknown')}\n\n")
            
            # Nose analysis
            nose_analysis = analysis_results.get('nose_analysis', {})
            if 'error' not in nose_analysis:
                f.write("Nose Analysis:\n")
                f.write(f"  - Nose Deviation: {nose_analysis.get('nose_deviation', 0):.2f} pixels\n")
                f.write(f"  - Deviation from Vertical: {nose_analysis.get('deviation_from_vertical', 0):.2f} degrees\n")
                f.write(f"  - Severity: {nose_analysis.get('severity', 'Unknown')}\n\n")
            
            # Recommendations
            f.write("RECOMMENDATIONS:\n")
            f.write("-" * 80 + "\n")
            recommendations = self.generate_medical_recommendations(analysis_results)
            for i, rec in enumerate(recommendations, 1):
                f.write(f"{i}. {rec}\n")
            
            # AI recommendations if available
            if self.use_ai:
                ai_rec = self.generate_ai_recommendations(analysis_results)
                if ai_rec:
                    f.write("\n\nAI-POWERED RECOMMENDATIONS:\n")
                    f.write("-" * 80 + "\n")
                    f.write(ai_rec + "\n")
            
            f.write("\n" + "=" * 80 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 80 + "\n")
        
        print(f"\n✓ Analysis report saved to: {output_file}")


def main():
    """Main function to run the facial asymmetry analyzer."""
    print("=" * 80)
    print("FACIAL ASYMMETRY ANALYSIS AND ABNORMALITY DETECTION SYSTEM")
    print("=" * 80)
    print("\nIMPORTANT: This tool is for educational purposes only.")
    print("It is NOT a substitute for professional medical diagnosis.\n")
    
    # Check for AI availability
    use_ai = False
    if OPENAI_AVAILABLE:
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            response = input("OpenAI API key found. Use AI for recommendations? (y/n): ").lower()
            use_ai = response == 'y'
        else:
            print("OpenAI API key not found. Using rule-based recommendations.")
            print("To use AI, set OPENAI_API_KEY environment variable.\n")
    
    # Initialize analyzer
    analyzer = FacialAsymmetryAnalyzer(use_ai=use_ai)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return
    
    print("\nCamera initialized. Instructions:")
    print("- Position your face in the center of the frame")
    print("- Look directly at the camera")
    print("- Ensure good lighting")
    print("- Press SPACE to capture and analyze")
    print("- Press 'q' to quit\n")
    
    frame_count = 0
    analysis_done = False
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Process frame for face detection
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = analyzer.face_mesh.process(rgb_frame)
        
        # Draw face mesh if detected
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                analyzer.mp_drawing.draw_landmarks(
                    frame,
                    face_landmarks,
                    analyzer.mp_face_mesh.FACEMESH_CONTOURS,
                    None,
                    analyzer.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1)
                )
        
        # Add instructions
        cv2.putText(frame, "Press SPACE to analyze | 'q' to quit", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if analysis_done:
            cv2.putText(frame, "Analysis complete! Check report file.", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        cv2.imshow('Facial Asymmetry Analyzer', frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord(' '):  # Spacebar to analyze
            print("\nAnalyzing face...")
            analysis_results = analyzer.analyze_frame(frame)
            
            if 'error' in analysis_results:
                print(f"Error: {analysis_results['error']}")
            else:
                print("\nAnalysis complete!")
                print(f"Overall Severity: {analysis_results.get('overall_severity', 'Unknown')}")
                
                # Save report
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                report_file = f"facial_analysis_report_{timestamp}.txt"
                analyzer.save_analysis_report(analysis_results, report_file)
                
                # Print recommendations
                print("\nRecommendations:")
                recommendations = analyzer.generate_medical_recommendations(analysis_results)
                for i, rec in enumerate(recommendations, 1):
                    print(f"  {i}. {rec}")
                
                analysis_done = True
    
    cap.release()
    cv2.destroyAllWindows()
    print("\nProgram terminated.")


if __name__ == "__main__":
    main()
