# Facial Asymmetry Analysis and Abnormality Detection System

A comprehensive Python application that uses computer vision and facial landmark detection to analyze facial asymmetry and provide medically-informed recommendations.

## ⚠️ IMPORTANT DISCLAIMER

**This tool is for educational and informational purposes only. It is NOT a substitute for professional medical diagnosis or treatment. Always consult with qualified healthcare professionals for medical concerns.**

## Features

- **Real-time Facial Landmark Detection**: Uses MediaPipe Face Mesh to detect 468 facial landmarks
- **Comprehensive Asymmetry Analysis**:
  - Eye symmetry and alignment analysis
  - Overall facial symmetry measurement
  - Mouth and jaw alignment
  - Nose deviation analysis
- **Medically-Informed Recommendations**: Based on established medical research and clinical guidelines
- **AI-Powered Analysis** (Optional): Integration with OpenAI GPT-4 for enhanced recommendations
- **Detailed Reports**: Generates comprehensive analysis reports with findings and recommendations
- **Medical Source Documentation**: Includes references to medical research and clinical information

## Requirements

- Python 3.8 or higher
- Webcam/camera access
- Required Python packages (see `requirements.txt`)

## Installation

1. Clone or download this repository

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. (Optional) For AI-powered recommendations, set your OpenAI API key:
```bash
export OPENAI_API_KEY="your-api-key-here"
```
Or create a `.env` file with:
```
OPENAI_API_KEY=your-api-key-here
```

## Usage

Run the main program:
```bash
python facial_asymmetry_analyzer.py
```

### Instructions:

1. **Position your face**: Center your face in the camera frame
2. **Look directly at the camera**: Ensure good eye contact
3. **Good lighting**: Make sure your face is well-lit
4. **Capture**: Press `SPACE` to capture and analyze your face
5. **Quit**: Press `q` to exit the program

### Output

The program will:
- Display real-time facial landmark detection
- Perform comprehensive asymmetry analysis
- Generate a detailed report file (`facial_analysis_report_TIMESTAMP.txt`)
- Display recommendations in the console

## Analysis Components

### 1. Eye Asymmetry Analysis
- Measures eye width and height differences
- Analyzes vertical alignment
- Detects potential ptosis, strabismus, or other eye-related conditions

### 2. Facial Symmetry Analysis
- Calculates overall facial symmetry using key landmark pairs
- Measures deviation from facial midline
- Provides asymmetry percentage scores

### 3. Mouth Symmetry Analysis
- Analyzes mouth corner alignment
- Detects jaw asymmetry
- Identifies potential TMJ or facial nerve issues

### 4. Nose Alignment Analysis
- Measures nose deviation from vertical
- Calculates nasal angle
- Detects potential septal deviation

## Medical Accuracy

This system is based on:
- Established facial landmark detection methods (MediaPipe)
- Medical research on normal facial asymmetry ranges
- Clinical guidelines for when asymmetry requires attention
- References to peer-reviewed medical literature

See `medical_sources.txt` for complete list of medical references and sources.

## Severity Classification

The system classifies findings into four categories:
- **Normal**: Within expected range (< 2% asymmetry)
- **Mild**: Slight asymmetry (2-5%)
- **Moderate**: Noticeable asymmetry (5-10%)
- **Significant**: Marked asymmetry (> 10%)

## Recommendations

The system provides recommendations based on:
- Severity of detected asymmetry
- Specific areas of concern (eyes, mouth, nose)
- Medical guidelines for when to seek professional evaluation
- Warning signs requiring immediate attention

## Limitations

- **Not a diagnostic tool**: Cannot diagnose medical conditions
- **Requires good image quality**: Lighting and positioning affect accuracy
- **Single frame analysis**: Does not track changes over time
- **Normal variation**: Minor asymmetry is common and usually not concerning
- **Professional evaluation required**: Always consult healthcare professionals for medical concerns

## When to Seek Medical Attention

Consult a healthcare professional if you experience:
- **Sudden onset** of facial asymmetry
- **Progressive worsening** over time
- **Associated symptoms**: pain, numbness, weakness, vision changes
- **Functional impairment**: difficulty speaking, chewing, or breathing
- **Significant asymmetry** affecting quality of life

## Medical Sources

All medical information and recommendations are based on peer-reviewed research and clinical guidelines. See `medical_sources.txt` for complete documentation of sources.

## Technical Details

### Facial Landmark Detection
- Uses MediaPipe Face Mesh (468 landmarks)
- Real-time processing at 30+ FPS
- Robust to lighting variations

### Analysis Algorithms
- Euclidean distance calculations for measurements
- Angle calculations for alignment analysis
- Statistical analysis of symmetry pairs
- Severity classification based on medical thresholds

### AI Integration (Optional)
- Uses OpenAI GPT-4 for enhanced recommendations
- Conservative, medically-informed responses
- Emphasizes professional medical evaluation

## File Structure

```
.
├── facial_asymmetry_analyzer.py  # Main program
├── requirements.txt               # Python dependencies
├── medical_sources.txt            # Medical references and sources
└── README.md                      # This file
```

## Troubleshooting

### Camera not working
- Ensure camera permissions are granted
- Check if another application is using the camera
- Try a different camera index: modify `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)`

### Face not detected
- Ensure good lighting
- Position face directly in front of camera
- Remove obstructions (glasses, masks, etc.)
- Ensure face is fully visible in frame

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version (3.8+ required)

## Contributing

This is an educational tool. Contributions should maintain medical accuracy and include proper disclaimers.

## License

This project is for educational purposes. Use responsibly and always consult healthcare professionals for medical concerns.

## Contact

For questions or concerns about medical accuracy, please consult with qualified healthcare professionals.

---

**Remember: This tool is for informational purposes only. Always consult healthcare professionals for medical diagnosis and treatment.**
