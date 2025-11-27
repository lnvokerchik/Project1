# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install opencv-python mediapipe numpy
```

### Step 2: Run the Program
```bash
python3 facial_asymmetry_detector.py
```

### Step 3: Position Yourself
- Face the camera directly
- Ensure good lighting
- Stay 2-3 feet from camera
- Keep still for best results

## 🎮 Controls

- **Q** - Quit
- **S** - Save screenshot

## 📊 Understanding Results

### Status Indicators

🟢 **NORMAL SYMMETRY** (< 10%)
- Your face shows normal symmetry
- No action needed

🟠 **SLIGHT ASYMMETRY** (10-15%)
- Mild asymmetry detected
- Often normal, but monitor if persistent
- Some natural asymmetry is common

🔴 **ABNORMALITY DETECTED** (> 15%)
- Significant asymmetry detected
- Consider consulting a healthcare professional
- May be due to camera angle, expression, or actual asymmetry

## ⚠️ Important Notes

1. **Not a medical tool** - For educational purposes only
2. **Natural asymmetry is normal** - Everyone has some
3. **Expressions matter** - Keep neutral face for baseline
4. **Camera angle critical** - Face camera directly
5. **Good lighting essential** - Ensure even illumination

## 🔧 Troubleshooting

**Camera not working?**
```bash
# Try different camera index
# Edit facial_asymmetry_detector.py line ~366
detector.run(camera_index=1)  # Try 0, 1, or 2
```

**No face detected?**
- Improve lighting
- Move closer to camera
- Ensure face is fully visible
- Face camera directly

**Low performance?**
- Close other applications
- Ensure good lighting (faster detection)
- Update graphics drivers

## 📖 More Information

See `README.md` for:
- Detailed documentation
- How the algorithm works
- Medical context
- Advanced usage examples

See `example_usage.py` for:
- Code examples
- Image processing
- Video analysis
- Custom configurations

## 🏥 Medical Disclaimer

This is NOT a medical device. If you notice sudden facial asymmetry changes or have health concerns, consult a healthcare professional immediately. Conditions like stroke or Bell's palsy require immediate medical attention.

## 📝 Example Session

```bash
$ python3 facial_asymmetry_detector.py

==================================================
Facial Asymmetry Detection System
==================================================

DISCLAIMER:
This tool is for educational and informational purposes only.
[...]

Facial Asymmetry Detector Started
Press 'q' to quit
Press 's' to save current frame
--------------------------------------------------

Frame 0:
  Overall Asymmetry: 8.45%
  Status: NORMAL

Frame 30:
  Overall Asymmetry: 7.32%
  Status: NORMAL
```

## 🎯 Tips for Accurate Results

1. **Setup**
   - Clean camera lens
   - Position camera at eye level
   - Remove glasses (if possible)
   - Ensure uniform background

2. **Lighting**
   - Face light source
   - Avoid backlighting
   - Use even, soft lighting
   - Natural light works well

3. **Positioning**
   - Look directly at camera
   - Keep head level
   - Center your face in frame
   - Maintain distance (2-3 feet)

4. **During Analysis**
   - Keep still
   - Maintain neutral expression
   - Breathe normally
   - Avoid talking initially

5. **Testing Expressions**
   - Start with neutral face (baseline)
   - Try smiling (expect increased asymmetry)
   - Try raising eyebrows (compare sides)
   - Return to neutral to see changes

## 🔬 What's Being Analyzed?

The program analyzes:
- **Eyes** - Size, position, shape
- **Eyebrows** - Height, arch, alignment
- **Cheeks** - Contour, position
- **Mouth** - Position, corners, alignment

It compares left and right sides by:
1. Finding facial landmarks (468 points)
2. Calculating face center line
3. Mirroring right side to left
4. Measuring distances between mirrored and actual points
5. Computing asymmetry percentages

## 📞 Need Help?

Check these resources:
1. `README.md` - Full documentation
2. `example_usage.py` - Code examples
3. MediaPipe docs - https://mediapipe.dev/
4. OpenCV docs - https://opencv.org/

---

**Ready to start?** Run: `python3 facial_asymmetry_detector.py`
