"""
Facial Asymmetry Analyzer - Web Application

A Flask-based web application for real-time facial asymmetry analysis
using computer vision and AI-powered recommendations.

This application is for educational and screening purposes only.
It is not a substitute for professional medical diagnosis.
"""

import os
import base64
import json
import cv2
import numpy as np
from io import BytesIO
from PIL import Image
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
from datetime import datetime

from facial_landmarks import FaceLandmarkDetector, FacialLandmarks
from asymmetry_analyzer import FacialAsymmetryAnalyzer, format_analysis_report
from ai_recommendations import AIRecommendationEngine, AIRecommendation

app = Flask(__name__)
CORS(app)

# Initialize components
detector = FaceLandmarkDetector(static_image_mode=True)
analyzer = FacialAsymmetryAnalyzer()

# Check for OpenAI API key
use_openai = os.getenv("OPENAI_API_KEY") is not None
ai_engine = AIRecommendationEngine(use_openai=use_openai)


def decode_base64_image(base64_string: str) -> np.ndarray:
    """Decode a base64 image string to OpenCV format."""
    # Remove data URL prefix if present
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    
    # Decode base64
    image_data = base64.b64decode(base64_string)
    
    # Convert to PIL Image
    pil_image = Image.open(BytesIO(image_data))
    
    # Convert to RGB if necessary
    if pil_image.mode != "RGB":
        pil_image = pil_image.convert("RGB")
    
    # Convert to numpy array (OpenCV format)
    opencv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    
    return opencv_image


def encode_image_to_base64(image: np.ndarray) -> str:
    """Encode an OpenCV image to base64 string."""
    _, buffer = cv2.imencode('.jpg', image)
    base64_string = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{base64_string}"


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_image():
    """
    Analyze an uploaded image for facial asymmetry.
    
    Accepts:
        - JSON with base64 image data
        - Form data with image file
    
    Returns:
        JSON with analysis results and recommendations
    """
    try:
        # Get image from request
        if request.is_json:
            data = request.get_json()
            if 'image' not in data:
                return jsonify({'error': 'No image provided'}), 400
            image = decode_base64_image(data['image'])
        else:
            if 'image' not in request.files:
                return jsonify({'error': 'No image file provided'}), 400
            file = request.files['image']
            file_bytes = np.frombuffer(file.read(), np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if image is None:
            return jsonify({'error': 'Failed to decode image'}), 400
        
        # Detect facial landmarks
        landmarks = detector.detect(image)
        
        if landmarks is None:
            return jsonify({
                'error': 'No face detected',
                'message': 'Please ensure your face is clearly visible, well-lit, and centered in the frame.'
            }), 400
        
        # Perform asymmetry analysis
        analysis = analyzer.analyze_full_face(landmarks)
        
        # Generate AI recommendations
        recommendations = ai_engine.generate_recommendation(analysis)
        
        # Draw landmarks on image for visualization
        annotated_image = detector.draw_landmarks(image, landmarks)
        annotated_base64 = encode_image_to_base64(annotated_image)
        
        # Prepare response
        response = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'annotated_image': annotated_base64,
            'analysis': {
                'overall_asymmetry_percent': round(analysis.overall_asymmetry_percent, 2),
                'overall_level': analysis.overall_level.value,
                'requires_urgent_attention': analysis.requires_urgent_attention,
                'regions': {
                    'eyes': {
                        'asymmetry_percent': round(analysis.eye_analysis.overall_asymmetry_percent, 2),
                        'level': analysis.eye_analysis.level.value,
                        'concerns': analysis.eye_analysis.concerns
                    },
                    'eyebrows': {
                        'asymmetry_percent': round(analysis.eyebrow_analysis.overall_asymmetry_percent, 2),
                        'level': analysis.eyebrow_analysis.level.value,
                        'concerns': analysis.eyebrow_analysis.concerns
                    },
                    'nose': {
                        'asymmetry_percent': round(analysis.nose_analysis.overall_asymmetry_percent, 2),
                        'level': analysis.nose_analysis.level.value,
                        'concerns': analysis.nose_analysis.concerns
                    },
                    'mouth': {
                        'asymmetry_percent': round(analysis.mouth_analysis.overall_asymmetry_percent, 2),
                        'level': analysis.mouth_analysis.level.value,
                        'concerns': analysis.mouth_analysis.concerns
                    },
                    'jaw': {
                        'asymmetry_percent': round(analysis.jaw_analysis.overall_asymmetry_percent, 2),
                        'level': analysis.jaw_analysis.level.value,
                        'concerns': analysis.jaw_analysis.concerns
                    },
                    'cheeks': {
                        'asymmetry_percent': round(analysis.cheek_analysis.overall_asymmetry_percent, 2),
                        'level': analysis.cheek_analysis.level.value,
                        'concerns': analysis.cheek_analysis.concerns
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
                'follow_up_timeline': recommendations.follow_up_timeline,
                'confidence_level': recommendations.confidence_level
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'error': 'Analysis failed',
            'message': str(e)
        }), 500


@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'ai_mode': 'openai' if use_openai else 'rule-based',
        'version': '1.0.0'
    })


@app.route('/references')
def get_references():
    """Return scientific references used in the analysis."""
    references_path = os.path.join(os.path.dirname(__file__), 'scientific_references.txt')
    try:
        with open(references_path, 'r') as f:
            content = f.read()
        return Response(content, mimetype='text/plain')
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║         FACIAL ASYMMETRY ANALYZER - Web Application          ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  DISCLAIMER: This tool is for educational and screening      ║
    ║  purposes only. It is NOT a substitute for professional      ║
    ║  medical diagnosis. Always consult qualified healthcare      ║
    ║  providers for medical concerns.                             ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
