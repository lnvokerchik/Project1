# Facial Asymmetry and Abnormality Detection System

A real-time facial asymmetry analysis system that uses computer vision to detect facial abnormalities through camera input.

## Features

- **Real-time Face Detection**: Uses MediaPipe Face Mesh for accurate facial landmark detection
- **Symmetry Analysis**: Analyzes eye, mouth, and nose symmetry
- **Abnormality Detection**: Determines if facial asymmetry exceeds normal thresholds
- **Visual Feedback**: Displays real-time analysis results on video feed
- **Frame Capture**: Save analyzed frames for review

## Requirements

- Python 3.7 or higher
- Webcam/camera device
- Required Python packages (see `requirements.txt`)

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the facial asymmetry detector:

```bash
python facial_asymmetry_detector.py
```

### Controls

- **'q'**: Quit the application
- **'s'**: Save current frame with analysis overlay

### How It Works

1. The program captures video frames from your camera
2. MediaPipe Face Mesh detects facial landmarks (468 points)
3. The system calculates symmetry metrics for:
   - **Eyes**: Width and vertical alignment
   - **Mouth**: Horizontal and vertical positioning
   - **Nose**: Deviation from face center and width symmetry
4. An overall asymmetry score is calculated
5. Abnormalities are flagged if asymmetry exceeds thresholds:
   - Eye asymmetry > 15%
   - Mouth asymmetry > 20%
   - Nose asymmetry > 15%
   - Overall asymmetry > 18%

### Output

The program displays:
- Real-time video feed with facial landmarks overlay
- Status indicator (NORMAL or ABNORMALITY DETECTED)
- Symmetry percentages for each facial feature
- Detailed abnormality reasons

Console output shows periodic analysis results every 30 frames.

## Technical Details

### Symmetry Metrics

- **Eye Asymmetry**: Compares left and right eye widths and vertical positions
- **Mouth Asymmetry**: Measures deviation from facial center and vertical alignment
- **Nose Asymmetry**: Calculates horizontal deviation and width differences

All metrics are normalized by facial dimensions to account for different face sizes and camera distances.

### Thresholds

The abnormality thresholds are configurable in the `detect_abnormality()` method. These values can be adjusted based on:
- Medical standards
- Clinical requirements
- Specific use cases

## Notes

- Ensure good lighting for best results
- Face the camera directly for accurate analysis
- Keep a consistent distance from the camera
- The system works best with a single face in frame

## Disclaimer

This tool is for educational and research purposes. It should not be used as a substitute for professional medical diagnosis or evaluation. Always consult with qualified healthcare professionals for medical assessments.
