# Facial Asymmetry Detection System

A real-time computer vision application that analyzes facial asymmetry using your webcam and detects potential abnormalities.

## ⚠️ Medical Disclaimer

**IMPORTANT:** This tool is for educational and informational purposes only. It is **NOT** a medical diagnostic tool and should **NOT** be used for medical diagnosis or treatment decisions. Always consult qualified healthcare professionals for medical advice and diagnosis.

## Features

- **Real-time facial analysis** using webcam
- **Comprehensive asymmetry metrics** for multiple facial features:
  - Eyes
  - Eyebrows
  - Cheeks
  - Mouth
- **Visual feedback** with overlay showing:
  - Facial landmarks and mesh
  - Center line of face
  - Asymmetry percentages
  - Overall status (Normal/Warning/Abnormality Detected)
- **Automatic abnormality detection** based on asymmetry thresholds
- **Screenshot capability** to save analysis results

## How It Works

### 1. Face Detection & Landmark Extraction
The program uses MediaPipe's Face Mesh to detect 468 facial landmarks in real-time. These landmarks precisely map key features of the face.

### 2. Symmetry Analysis
The algorithm:
- Identifies the vertical center line of the face
- Compares corresponding left and right facial features
- Mirrors right-side landmarks to the left side
- Calculates distances between mirrored points and actual points
- Normalizes measurements relative to face width

### 3. Abnormality Detection
- **Normal**: Asymmetry < 10%
- **Warning**: Asymmetry 10-15% (slight asymmetry, often normal)
- **Abnormality Detected**: Asymmetry > 15%

### Asymmetry Metrics
For each facial feature, the system calculates:
- Mean distance between mirrored and actual points
- Maximum deviation
- Relative asymmetry (normalized by face width)
- Overall asymmetry score (average across all features)

## Installation

### Prerequisites
- Python 3.7 or higher
- Webcam
- pip package manager

### Setup

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install opencv-python mediapipe numpy
```

## Usage

### Basic Usage

Run the program:
```bash
python facial_asymmetry_detector.py
```

### Controls
- **Q**: Quit the application
- **S**: Save current frame as PNG image

### Tips for Best Results
1. **Good lighting**: Ensure your face is well-lit and evenly illuminated
2. **Face the camera directly**: Look straight at the camera for accurate analysis
3. **Keep still**: Minimize head movements during analysis
4. **Neutral expression**: Start with a neutral face, though you can test different expressions
5. **Distance**: Position yourself about 2-3 feet from the camera
6. **Clean background**: A simple background helps with detection

## Understanding the Results

### The Display

The program shows:
- **Blue mesh**: Facial landmark connections
- **Yellow line**: Vertical center line of your face
- **White panel**: Analysis results panel showing:
  - Overall asymmetry percentage
  - Individual feature asymmetry (eyes, eyebrows, cheeks, mouth)
  - Status indicator
  - Recommendations (if applicable)

### Interpreting Asymmetry Scores

- **0-10%**: Normal range - most human faces have some natural asymmetry
- **10-15%**: Slight asymmetry - may be normal or worth monitoring
- **>15%**: Significant asymmetry - may warrant professional evaluation

### Important Notes

1. **Natural asymmetry is normal**: No human face is perfectly symmetrical
2. **Expressions affect results**: Smiling, frowning, or other expressions will increase asymmetry
3. **Camera angle matters**: Ensure you're facing the camera directly
4. **False positives can occur**: Poor lighting or camera angles can affect results
5. **Not a substitute for medical diagnosis**: This tool cannot diagnose medical conditions

## Medical Context

Facial asymmetry can be:
- **Normal**: Natural variation in human faces
- **Developmental**: Present from birth or early development
- **Acquired**: From injury, surgery, or other causes
- **Neurological**: Associated with conditions like Bell's palsy or stroke
- **Skeletal**: Related to jaw or bone structure

**If you notice sudden changes in facial symmetry or have concerns, consult a healthcare professional immediately.**

## Technical Details

### Dependencies
- **OpenCV**: Camera capture and image processing
- **MediaPipe**: Face mesh detection and landmark tracking
- **NumPy**: Numerical computations and geometry

### Facial Landmarks Used
The program analyzes specific landmark groups:
- **Eyes**: 6 landmarks per eye
- **Eyebrows**: 5 landmarks per eyebrow
- **Cheeks**: 5 landmarks per cheek
- **Mouth**: 5 landmarks per side
- **Center reference**: 7 landmarks along nose and face center

### Algorithm Overview
```
1. Capture video frame
2. Detect face and extract 468 landmarks
3. Calculate vertical center line
4. For each feature pair (left/right):
   a. Mirror right side landmarks to left
   b. Calculate distances between mirrored and actual points
   c. Compute relative asymmetry metric
5. Aggregate metrics for overall score
6. Apply thresholds for abnormality detection
7. Display results with visual overlay
```

## Troubleshooting

### Camera not working
- Check if another application is using the camera
- Try changing camera index in code (0, 1, 2, etc.)
- Verify camera permissions

### No face detected
- Ensure adequate lighting
- Move closer to or farther from camera
- Face the camera directly
- Check if your face is in frame

### Low FPS / Laggy performance
- Close other applications
- Reduce camera resolution in code
- Use a more powerful computer
- Ensure good lighting (helps detection speed)

### Inaccurate results
- Check lighting conditions
- Ensure you're facing camera directly
- Stay still during measurement
- Keep a neutral expression
- Clean your camera lens

## Limitations

1. **Not a medical device**: Cannot diagnose medical conditions
2. **Environmental sensitivity**: Affected by lighting, camera quality, and angles
3. **Expression dependent**: Facial expressions significantly affect measurements
4. **No longitudinal tracking**: Doesn't track changes over time
5. **Single face only**: Analyzes one face at a time
6. **2D analysis**: Works from 2D camera images, not true 3D scanning

## Future Enhancements

Potential improvements:
- 3D facial scanning support
- Longitudinal tracking with data storage
- Machine learning for abnormality classification
- Multi-angle analysis
- Expression-normalized measurements
- Comparative analysis against population norms
- Report generation with charts
- Mobile app version

## License

This project is provided as-is for educational purposes.

## Contributing

Contributions are welcome! Areas for improvement:
- Enhanced accuracy algorithms
- Better visualization
- Additional metrics
- Performance optimization
- Documentation improvements

## Acknowledgments

- Built with [MediaPipe](https://mediapipe.dev/) by Google
- Uses [OpenCV](https://opencv.org/) for computer vision
- Inspired by medical facial analysis research

## References

For more information on facial asymmetry:
- Medical facial asymmetry assessment techniques
- MediaPipe Face Mesh documentation
- Computer vision in medical applications
- Facial landmark detection research

---

**Remember**: This is an educational tool. For medical concerns, always consult qualified healthcare professionals.
