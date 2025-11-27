# Facial Asymmetry Scanner

This repository contains a lightweight real-time facial asymmetry analyzer built on
top of [MediaPipe FaceMesh](https://developers.google.com/mediapipe/solutions/vision/face_mesh)
and OpenCV. The program streams your webcam feed, mirrors key facial landmarks,
and reports whether the measured imbalance exceeds a configurable threshold.

> ⚠️ **Disclaimer:** This tool is **not** a medical diagnostic device. It is
> intended for exploratory / educational scenarios and should not be used to
> make clinical decisions.

## Setup

1. Create a virtual environment (recommended) and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Ensure a webcam is available and not used by another application.

## Usage

Run the analyzer with the default webcam (`index 0`):

```bash
python main.py
```

Common flags:

- `--camera-index`: Select a different webcam index.
- `--threshold`: Set an asymmetry percentage above which the frame is flagged
  as "Potential abnormality detected" (default `6.5`%).
- `--no-display`: Skip rendering windows and print textual updates only.
- `--status-interval`: Control how often status lines are printed (seconds).

Press `q` or `Esc` to exit the viewer.

## How it works

1. MediaPipe FaceMesh predicts 468 facial landmarks per frame.
2. A subset of symmetric landmark pairs (eyes, brows, cheeks, mouth, jaw) is
   compared after mirroring the right side across an estimated facial midline.
3. The mean deviation is normalized by the detected face width to obtain an
   asymmetry percentage.
4. Frames exceeding the threshold are highlighted in red, otherwise green.

You can tweak the pair definitions under `facial_symmetry/landmark_pairs.py`
to focus on specific facial regions or experiment with different thresholds.