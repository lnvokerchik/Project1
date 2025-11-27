# Facial Asymmetry Analyzer

This project provides a small Python application that captures frames from a webcam, extracts facial landmarks with MediaPipe Face Mesh, and computes an asymmetry score to flag potential abnormalities. The result is overlaid in real time with guidance on the screen.

## Prerequisites

- Python 3.10+
- A webcam accessible from your machine
- A well-lit environment with the subject looking directly at the camera

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the camera analyzer (press `q` or `Esc` to exit):

```bash
python -m facial_asymmetry.camera_app --camera 0
```

Optional flags:

- `--threshold 0.2` – adjust sensitivity for abnormal classification.
- `--smoothing 0.5` – tune how quickly the score reacts to changes (0 disables smoothing).
- `--no-mirror` – disable the mirrored preview if you prefer the raw camera orientation.

## Notes

- The asymmetry score is heuristic and **not** a medical diagnosis. Use it for experimentation or as a building block for more advanced screening tools.
- Good lighting and facing the camera head-on significantly improve the stability of the score.