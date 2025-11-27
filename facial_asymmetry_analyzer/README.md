# Facial Asymmetry Analyzer 🔬

An AI-powered facial asymmetry analysis tool that uses computer vision and medical knowledge to provide screening-level assessment of facial symmetry. Built with scientific accuracy and clinical relevance in mind.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-Educational-green.svg)

## ⚠️ IMPORTANT DISCLAIMER

**This tool is for EDUCATIONAL and SCREENING purposes only. It is NOT a medical device and does NOT provide medical diagnosis.**

- Do not use this tool to make medical decisions
- Always consult qualified healthcare professionals for medical concerns
- If you experience sudden facial changes, seek immediate medical attention
- This software has not been approved by FDA, CE, or any regulatory body

## 🌟 Features

- **Real-time Camera Analysis**: Capture and analyze your face directly from webcam
- **Image Upload**: Upload existing photos for analysis
- **468-Point Facial Landmark Detection**: Using MediaPipe Face Mesh for precise measurements
- **Regional Analysis**: Detailed breakdown by facial regions (eyes, eyebrows, nose, mouth, jaw, cheeks)
- **AI-Powered Recommendations**: Intelligent suggestions based on medical literature
- **Pattern Recognition**: Detection of patterns associated with various conditions
- **Scientific References**: All analysis methods backed by peer-reviewed research

## 📋 Scientific Basis

This tool uses established scientific methodology from:

- **Farkas LG (1994)**: "Anthropometry of the Head and Face" - Standard facial landmarks
- **Ercan I, et al. (2008)**: "Facial asymmetry in young healthy subjects" - Normal asymmetry thresholds
- **House JW, Brackmann DE (1985)**: "Facial nerve grading system" - Clinical assessment criteria
- **Goldstein LB, Simel DL (2005)**: "Is this patient having a stroke?" - FAST assessment methodology
- **MediaPipe (2019)**: 468-point facial landmark detection system

See `scientific_references.txt` for complete list of sources.

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Webcam (for real-time analysis)

### Setup

1. **Clone the repository**
```bash
cd facial_asymmetry_analyzer
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **(Optional) Set up OpenAI API** for enhanced AI recommendations
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## 💻 Usage

### Web Interface (Recommended)

Start the web application:

```bash
python app.py
```

Then open your browser to `http://localhost:5000`

### Command Line Interface

For quick analysis of an image:

```bash
python cli.py --image path/to/your/image.jpg
```

Options:
- `--image`: Path to image file
- `--camera`: Use webcam for real-time analysis
- `--output`: Save analysis report to file
- `--json`: Output in JSON format

### Python API

```python
from facial_landmarks import FaceLandmarkDetector
from asymmetry_analyzer import FacialAsymmetryAnalyzer, format_analysis_report
from ai_recommendations import AIRecommendationEngine
import cv2

# Load image
image = cv2.imread('face.jpg')

# Detect landmarks
detector = FaceLandmarkDetector(static_image_mode=True)
landmarks = detector.detect(image)

# Analyze asymmetry
analyzer = FacialAsymmetryAnalyzer()
analysis = analyzer.analyze_full_face(landmarks)

# Get AI recommendations
ai_engine = AIRecommendationEngine()
recommendations = ai_engine.generate_recommendation(analysis)

# Print report
print(format_analysis_report(analysis))
```

## 📊 Understanding Results

### Asymmetry Levels

| Level | Percentage | Meaning |
|-------|------------|---------|
| **Normal** | 0-3% | Within healthy range, minor asymmetry expected |
| **Mild** | 3-5% | Slight variation, usually not concerning |
| **Moderate** | 5-10% | Notable asymmetry, consider evaluation |
| **Severe** | >10% | Significant asymmetry, evaluation recommended |

### Regions Analyzed

1. **Eyes**: Palpebral fissure width/height, position
2. **Eyebrows**: Height, arch position
3. **Nose**: Nostril symmetry, deviation from midline
4. **Mouth**: Corner position, lip symmetry (key for stroke detection)
5. **Jaw**: Angle symmetry, chin alignment
6. **Cheeks**: Prominence, nasolabial fold symmetry

### Conditions Screened

- **Bell's Palsy Pattern**: Unilateral weakness of eye, eyebrow, and mouth
- **Stroke Warning Signs**: Sudden mouth drooping (FAST assessment)
- **TMJ Indicators**: Jaw asymmetry patterns
- **Muscular Imbalance**: Facial muscle tone differences

## 🚨 When to Seek Medical Attention

**EMERGENCY (Call 911):**
- Sudden onset of facial drooping
- Facial weakness with arm weakness
- Difficulty speaking or understanding speech
- Sudden severe headache with facial changes

**Urgent (24-48 hours):**
- New facial weakness developing over hours/days
- Inability to close one eye completely
- Progressive worsening of facial symmetry

**Routine (1-2 weeks):**
- Persistent mild asymmetry
- Jaw pain or clicking with asymmetry
- Gradual changes in facial appearance

## 🔧 Technical Architecture

```
facial_asymmetry_analyzer/
├── app.py                    # Flask web application
├── cli.py                    # Command-line interface
├── facial_landmarks.py       # Face detection & landmarks
├── asymmetry_analyzer.py     # Asymmetry analysis algorithms
├── ai_recommendations.py     # AI recommendation engine
├── scientific_references.txt # Medical sources
├── requirements.txt          # Dependencies
├── templates/
│   └── index.html           # Web interface
└── static/                  # Static assets
```

## 📚 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main web interface |
| `/analyze` | POST | Analyze uploaded/captured image |
| `/health` | GET | Health check |
| `/references` | GET | Scientific references |

## 🤝 Contributing

This project is for educational purposes. Contributions that improve accuracy, add scientific references, or enhance the user experience are welcome.

## 📄 License

This software is provided for educational purposes only. It is not licensed for commercial use or medical diagnosis.

## 🙏 Acknowledgments

- MediaPipe team at Google for the face mesh model
- OpenCV community for computer vision tools
- Medical researchers whose work forms the scientific basis

## 📬 Support

For questions or issues:
1. Check the scientific references for methodology questions
2. Review the disclaimer for usage guidelines
3. Consult healthcare professionals for medical concerns

---

**Remember: This tool supplements but never replaces professional medical evaluation.**
