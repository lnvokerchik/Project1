from __future__ import annotations

"""Real-time facial asymmetry analyzer using MediaPipe and OpenCV."""

import argparse
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import cv2
import mediapipe as mp

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))

from facial_analysis.ai_engine import (
    AsymmetryAssessmentModel,
    AssessmentResult,
    RecommendationEngine,
)
from facial_analysis.landmark_metrics import SymmetryFeatures, extract_features


@dataclass
class FrameAnalysis:
    features: SymmetryFeatures
    assessment: AssessmentResult
    recommendations: List[str]


class RealTimeAnalyzer:
    def __init__(
        self,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.6,
    ) -> None:
        self.model = AsymmetryAssessmentModel()
        self.reco = RecommendationEngine()
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

    def analyze_frame(self, frame) -> Optional[FrameAnalysis]:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        if not results.multi_face_landmarks:
            return None

        landmarks = results.multi_face_landmarks[0].landmark
        features = extract_features(landmarks)
        assessment = self.model.evaluate(features)
        recommendations = self.reco.build(features, assessment)
        return FrameAnalysis(features, assessment, recommendations)

    def shutdown(self) -> None:
        self.face_mesh.close()


class ReportBuilder:
    @staticmethod
    def to_text(analysis: FrameAnalysis) -> str:
        lines = [
            "Facial Asymmetry Analysis",
            f"Timestamp: {datetime.utcnow().isoformat()}Z",
            f"Severity: {analysis.assessment.severity.replace('_', ' ').title()}",
            f"Composite Score: {analysis.assessment.score:.2f}",
            "Normalized Metrics:",
        ]
        for key, value in analysis.assessment.normalized_metrics.items():
            lines.append(f"  - {key}: {value:.2f}x clinical threshold")

        if analysis.assessment.risk_flags:
            lines.append("Flags: " + ", ".join(analysis.assessment.risk_flags))

        lines.append("Recommendations:")
        for rec in analysis.recommendations:
            lines.append(f"  - {rec}")

        lines.append(
            "Disclaimer: This tool offers screening guidance only and does not replace a clinical diagnosis."
        )
        return "\n".join(lines)

    @staticmethod
    def to_json(analysis: FrameAnalysis) -> str:
        payload = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "severity": analysis.assessment.severity,
            "score": round(analysis.assessment.score, 3),
            "normalized_metrics": analysis.assessment.normalized_metrics,
            "risk_flags": analysis.assessment.risk_flags,
            "recommendations": analysis.recommendations,
        }
        return json.dumps(payload, indent=2)


INSTRUCTION_TEXT = (
    "Press 'r' to log a detailed report, 'j' to save JSON, and 'q' to quit."
)


def draw_overlay(frame, analysis: Optional[FrameAnalysis]) -> None:
    cv2.rectangle(frame, (0, 0), (frame.shape[1], 80), (0, 0, 0), -1)
    y = 20
    cv2.putText(frame, INSTRUCTION_TEXT, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
    y += 20
    if analysis:
        severity_text = analysis.assessment.severity.replace("_", " ").title()
        cv2.putText(
            frame,
            f"Severity: {severity_text} | Score: {analysis.assessment.score:.2f}",
            (10, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0) if analysis.assessment.score < 0.55 else (0, 165, 255),
            2,
        )
        y += 20
        for key, value in analysis.assessment.normalized_metrics.items():
            cv2.putText(
                frame,
                f"{key}: {value:.2f}x",
                (10, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
            )
            y += 18
    else:
        cv2.putText(
            frame,
            "No face detected - align with the camera and ensure good lighting.",
            (10, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 255),
            1,
        )


def save_report(analysis: FrameAnalysis, directory: Path, json_format: bool = False) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    suffix = "json" if json_format else "txt"
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    file_path = directory / f"analysis-{timestamp}.{suffix}"
    if json_format:
        file_path.write_text(ReportBuilder.to_json(analysis))
    else:
        file_path.write_text(ReportBuilder.to_text(analysis))
    return file_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera-index", type=int, default=0, help="Camera index passed to OpenCV.")
    parser.add_argument("--min-detection", type=float, default=0.6, help="Face detection confidence.")
    parser.add_argument("--min-tracking", type=float, default=0.6, help="Face tracking confidence.")
    parser.add_argument("--report-dir", type=Path, default=Path("reports"), help="Folder for saved analyses.")
    parser.add_argument("--headless", action="store_true", help="Run a single capture without GUI (saves report).")
    return parser.parse_args()


def run_headless(analyzer: RealTimeAnalyzer, args: argparse.Namespace) -> None:
    cap = cv2.VideoCapture(args.camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not access camera index {args.camera_index}")
    ret, frame = cap.read()
    cap.release()
    if not ret:
        raise RuntimeError("Failed to read frame from camera")
    analysis = analyzer.analyze_frame(frame)
    if not analysis:
        raise RuntimeError("Unable to detect a face in the captured frame")
    path = save_report(analysis, args.report_dir)
    print(f"Saved report to {path}")


def main() -> None:
    args = parse_args()
    analyzer = RealTimeAnalyzer(
        min_detection_confidence=args.min_detection,
        min_tracking_confidence=args.min_tracking,
    )

    if args.headless:
        run_headless(analyzer, args)
        analyzer.shutdown()
        return

    cap = cv2.VideoCapture(args.camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera index {args.camera_index}")

    print("Starting facial asymmetry analyzer. " + INSTRUCTION_TEXT)
    last_analysis: Optional[FrameAnalysis] = None

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Camera frame not available; exiting.")
            break

        analysis = analyzer.analyze_frame(frame)
        if analysis:
            last_analysis = analysis

        draw_overlay(frame, analysis)
        cv2.imshow("Facial Asymmetry", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("r") and analysis:
            report_path = save_report(analysis, args.report_dir)
            print(f"Saved textual report to {report_path}")
        if key == ord("j") and analysis:
            report_path = save_report(analysis, args.report_dir, json_format=True)
            print(f"Saved JSON report to {report_path}")

    cap.release()
    cv2.destroyAllWindows()
    analyzer.shutdown()


if __name__ == "__main__":
    main()
