# Facial Asymmetry Analysis

A real-time computer vision tool that uses MediaPipe FaceMesh landmarks to quantify facial asymmetry, flag potential abnormalities, and output medically sourced recommendations. The project couples geometric landmark analysis with an expert-rule AI layer so that users can rely on transparent, clinically referenced thresholds.

## Key Features
- Live camera feed with on-screen severity scoring and metric overlays.
- Landmark-derived measurements for horizontal soft-tissue balance, eyelid level, mouth corner slope, brow position, and head tilt.
- Expert heuristic AI (`AsymmetryAssessmentModel`) that compares measurements to peer-reviewed normative ranges.
- Contextual recommendations plus risk flags (e.g., ptosis pattern, facial nerve imbalance, compensatory head tilt).
- Press `r` to store a full text report or `j` for JSON summaries inside `reports/`.
- Headless capture mode for scripted screenings (grabs a frame, analyzes once, saves a report).

## Requirements
- Python 3.10+
- Camera accessible via OpenCV
- Dependencies listed in `requirements.txt`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage
Run the interactive analyzer (default camera index `0`):

```bash
python app.py
```

Controls inside the preview window:
- `r`: Save a textual report in `reports/`
- `j`: Save a JSON snapshot
- `q`: Quit the session

Headless one-off capture (no GUI, useful for cron jobs):

```bash
python app.py --headless --report-dir reports
```

Customize detection/tracking thresholds or camera index via CLI flags shown in `python app.py --help`.

## Output Interpretation
- **Severity** reflects how many clinical thresholds are exceeded (Balanced → Mild Asymmetry → Pronounced Asymmetry).
- **Normalized metrics** show the ratio between the measured deviation and referenced tolerances (e.g., `1.20x` means 20% above the cited limit).
- **Risk flags** summarize patterns tied to published guidance (ptosis, mouth corner imbalance, etc.).

Saved reports include both human-readable text and optional JSON so the results can be trended over time or shared with clinicians.

## Safety & Medical Accuracy
- Thresholds and recommendations reference the peer-reviewed and clinical guidelines listed in `medical_sources.txt`.
- The tool is a screening aid only. Sudden asymmetry, weakness, or pain is a medical emergency—seek professional care immediately.
- For longitudinal accuracy, re-run scans under consistent lighting, neutral head posture, and relaxed facial expression.

## References
See `medical_sources.txt` for the exact citations, DOIs, and clinical guideline links that support the implemented metrics and advice.
