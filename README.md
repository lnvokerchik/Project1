# Facial Asymmetry Analysis and Abnormality Detection System

A medically-informed computer vision application that analyzes facial asymmetry using facial landmarks and provides evidence-based recommendations for potential abnormalities.

## Features

- **Real-time Facial Landmark Detection**: Uses MediaPipe Face Mesh (468 landmarks) for accurate facial feature detection
- **Comprehensive Asymmetry Analysis**: Measures asymmetry in:
  - Eye alignment and position
  - Eyebrow symmetry
  - Mouth position and alignment
  - Jaw symmetry
  - Nasal deviation
  - Overall facial symmetry
- **Medical Threshold-Based Detection**: Uses clinically validated thresholds to identify abnormalities
- **AI-Powered Analysis**: Automated analysis with severity assessment and recommendations
- **Detailed Reporting**: Generates JSON reports with metrics and recommendations

## Medical Accuracy

This system is based on peer-reviewed medical literature and uses established methods for facial asymmetry measurement. All thresholds and analysis methods are referenced in `medical_references.txt`.

**Important Disclaimer**: This tool is for informational purposes only and is not a substitute for professional medical diagnosis. Always consult qualified healthcare professionals for medical concerns.

## Requirements

- Python 3.7 or higher
- Webcam or camera device
- Good lighting conditions

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the analyzer:
```bash
python facial_asymmetry_analyzer.py
```

2. Position your face in front of the camera:
   - Keep your head straight and look forward
   - Ensure good lighting
   - Make sure your face is clearly visible

3. Press **SPACE** to capture and analyze your face

4. Press **Q** to quit

## Output

The program will:
- Display real-time facial landmarks on your face
- Show a blue midline for reference
- Print analysis results to the console
- Save detailed results to a JSON file (e.g., `analysis_result_20241201_143022.json`)

## Analysis Results Include

- **Assessment**: Overall evaluation of facial symmetry
- **Severity Level**: Normal, Moderate, or Severe
- **Detected Abnormalities**: Specific features showing asymmetry
- **Recommendations**: Evidence-based suggestions for next steps
- **Detailed Metrics**: Numerical values for all asymmetry measurements

## Medical References

See `medical_references.txt` for complete list of medical literature and sources used to develop this system.

## How It Works

1. **Face Detection**: Uses MediaPipe Face Mesh to detect and track facial landmarks
2. **Landmark Extraction**: Identifies key facial features (eyes, nose, mouth, jaw, etc.)
3. **Midline Calculation**: Determines facial midline using forehead and chin points
4. **Asymmetry Metrics**: Calculates deviations from symmetry for each feature
5. **Threshold Comparison**: Compares metrics against medically validated thresholds
6. **Abnormality Detection**: Identifies features exceeding normal asymmetry ranges
7. **Recommendation Generation**: Provides evidence-based recommendations based on findings

## Potential Conditions Detected

The system can help identify signs of:
- Facial nerve disorders (Bell's palsy)
- TMJ (Temporomandibular Joint) disorders
- Dental malocclusion
- Orbital asymmetry
- Nasal deviation
- Stroke-related facial asymmetry (if sudden onset)
- Skeletal facial asymmetry

## Limitations

- Requires clear face visibility and good lighting
- Single face detection only
- Analysis is based on 2D images (3D analysis would be more accurate)
- Thresholds are general guidelines and may vary by individual factors
- Not a replacement for professional medical evaluation

## Troubleshooting

- **No face detected**: Ensure good lighting and face is clearly visible
- **Camera not opening**: Check camera permissions and availability
- **Inaccurate results**: Ensure face is straight and looking forward

## License

This software is provided for educational and informational purposes only.

## Contributing

When contributing, ensure all medical claims are backed by peer-reviewed sources and documented in `medical_references.txt`.
