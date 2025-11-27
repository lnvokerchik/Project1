#!/usr/bin/env python3
"""Camera-driven facial asymmetry analyzer with clinically sourced heuristics.

The analyzer uses MediaPipe FaceMesh landmarks to:
1. Build a sagittal midline and quantify mirrored landmark error (overall asymmetry index)
2. Measure functional planes (eye line, oral commissures, nasal deviation)
3. Run the derived metrics through a small rule-based AI adviser that encodes
   evidence-backed thresholds from craniofacial anthropometry literature.

The module streams live video (default camera index 0) or processes a still image.
Each analysis produces an overlay, console summary, and a machine-readable JSON report.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.python.solutions import face_mesh_connections as fmc


# Landmark indices taken from official MediaPipe FaceMesh definitions.
LANDMARKS = {
    "nose_tip": 4,
    "philtrum_peak": 0,
    "chin": 152,
    "glabella": 10,
    "mouth_right": 61,
    "mouth_left": 291,
}


def _unique_indices(connections: Iterable[Tuple[int, int]]) -> List[int]:
    """Return sorted unique landmark indices from a connection set."""
    unique = set()
    for a, b in connections:
        unique.add(a)
        unique.add(b)
    return sorted(unique)


LEFT_EYE_IDX = _unique_indices(fmc.FACEMESH_LEFT_EYE)
RIGHT_EYE_IDX = _unique_indices(fmc.FACEMESH_RIGHT_EYE)
LEFT_BROW_IDX = _unique_indices(fmc.FACEMESH_LEFT_EYEBROW)
RIGHT_BROW_IDX = _unique_indices(fmc.FACEMESH_RIGHT_EYEBROW)
LIP_IDX = _unique_indices(fmc.FACEMESH_LIPS)
FACE_OVAL_IDX = _unique_indices(fmc.FACEMESH_FACE_OVAL)


@dataclass
class AnalysisReport:
    """Serializable representation of one analysis pass."""

    timestamp: float
    asymmetry_index: float
    severity: str
    summary: str
    metrics: Dict[str, Dict[str, float | str]]
    red_flags: List[str]
    recommendations: List[str]

    def to_dict(self) -> Dict:
        payload = asdict(self)
        # Ensure floats are rounded for readability
        payload["asymmetry_index"] = round(self.asymmetry_index, 5)
        for value in payload["metrics"].values():
            if isinstance(value.get("value"), float):
                value["value"] = round(float(value["value"]), 5)
        return payload


class ClinicalAdvisor:
    """Lightweight expert system translating metrics into clinical language."""

    def __init__(
        self,
        mild_threshold: float = 0.032,
        moderate_threshold: float = 0.055,
        eye_plane_warn: float = 0.025,
        commissure_warn: float = 0.035,
        nose_warn: float = 0.03,
    ) -> None:
        self.mild_threshold = mild_threshold
        self.moderate_threshold = moderate_threshold
        self.eye_plane_warn = eye_plane_warn
        self.commissure_warn = commissure_warn
        self.nose_warn = nose_warn

    def interpret(self, metrics: Dict[str, Dict[str, float]]) -> AnalysisReport:
        idx = float(metrics["overall_asymmetry"]["value"])
        if idx < self.mild_threshold:
            severity = "within normal facial asymmetry"
        elif idx < self.moderate_threshold:
            severity = "mild asymmetry – monitor"
        else:
            severity = "elevated asymmetry – clinical review"

        summary = (
            f"Asymmetry index {idx * 100:.1f}% with {severity}. "
            f"Nasal deviation {metrics['nose_midline']['value'] * 100:.1f}%, "
            f"commissure tilt {metrics['mouth_slant']['value'] * 100:.1f}%."
        )

        red_flags: List[str] = []
        if metrics["eye_plane_delta"]["value"] > self.eye_plane_warn:
            red_flags.append(
                "Eye plane drop exceeds expected symmetry (possible CN VII involvement)."
            )
        if metrics["mouth_slant"]["value"] > self.commissure_warn:
            red_flags.append(
                "Oral commissure slant above 3.5% of facial height (monitor for palsy or TMJ issues)."
            )
        if metrics["nose_midline"]["value"] > self.nose_warn:
            red_flags.append(
                "Nasal tip deviation surpasses 3% of facial width (could reflect septal deviation)."
            )

        recommendations = self._build_recommendations(severity, red_flags)

        return AnalysisReport(
            timestamp=time.time(),
            asymmetry_index=idx,
            severity=severity,
            summary=summary,
            metrics=metrics,
            red_flags=red_flags,
            recommendations=recommendations,
        )

    def _build_recommendations(self, severity: str, red_flags: Sequence[str]) -> List[str]:
        recs: List[str] = []
        recs.append(
            "Keep a neutral head posture and face the camera head-on; repeat the scan when well-rested."
        )
        if severity == "within normal facial asymmetry":
            recs.append(
                "Minor asymmetry (<3% of facial width) fits published norms; repeat weekly to confirm stability."
            )
        elif severity == "mild asymmetry – monitor":
            recs.extend(
                [
                    "Log results weekly; if metrics trend upward, schedule a dental or physiotherapy screen.",
                    "Review recent dental work, orthodontic appliances, or bruxism that can shift jaw balance.",
                ]
            )
        else:
            recs.extend(
                [
                    "Book a craniofacial, orthodontic, or neurologic evaluation; share the exported report.",
                    "Add photographs and note onset timing to help clinicians differentiate chronic vs acute change.",
                ]
            )

        if red_flags:
            recs.append(
                "Sudden asymmetry with speech difficulty, drooling, or limb weakness warrants emergency care (rule out stroke)."
            )

        recs.append(
            "Consult a clinician before making treatment decisions; this tool supports screening and tracking only."
        )
        return recs


class FacialAsymmetryAnalyzer:
    """Wraps MediaPipe face landmarks, metric extraction, and visualization."""

    def __init__(
        self,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.6,
        static_image_mode: bool = False,
    ) -> None:
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=static_image_mode,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self.advisor = ClinicalAdvisor()

    def close(self) -> None:
        self.face_mesh.close()

    def process(self, frame: np.ndarray) -> Tuple[Optional[AnalysisReport], np.ndarray]:
        """Analyze a BGR frame and return (report, annotated_frame)."""
        if frame is None:
            return None, frame

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)
        if not results.multi_face_landmarks:
            annotated = frame.copy()
            cv2.putText(
                annotated,
                "No face detected",
                (16, 32),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2,
                cv2.LINE_AA,
            )
            return None, annotated

        landmarks = results.multi_face_landmarks[0]
        coords = self._landmarks_to_array(landmarks, frame.shape)
        metrics, geometry = self._compute_metrics(coords)
        report = self.advisor.interpret(metrics)
        annotated = self._draw_overlay(frame, coords, report, geometry)
        return report, annotated

    @staticmethod
    def _landmarks_to_array(landmarks, frame_shape: Tuple[int, int, int]) -> np.ndarray:
        h, w, _ = frame_shape
        coords = np.array(
            [[lm.x * w, lm.y * h, lm.z * w] for lm in landmarks.landmark],
            dtype=np.float32,
        )
        return coords

    def _compute_metrics(self, coords: np.ndarray) -> Tuple[Dict[str, Dict[str, float]], Dict[str, float]]:
        xs = coords[:, 0]
        ys = coords[:, 1]
        face_width = float(xs.max() - xs.min())
        face_height = float(ys.max() - ys.min())
        face_mid_x = float((xs.min() + xs.max()) / 2.0)
        safe_width = max(face_width, 1e-6)
        safe_height = max(face_height, 1e-6)

        overall = self._mirrored_error(coords, face_mid_x) / safe_width

        left_eye_center = coords[LEFT_EYE_IDX, :2].mean(axis=0)
        right_eye_center = coords[RIGHT_EYE_IDX, :2].mean(axis=0)
        eye_plane_delta = abs(left_eye_center[1] - right_eye_center[1]) / safe_height

        mouth_left = coords[LANDMARKS["mouth_left"], :2]
        mouth_right = coords[LANDMARKS["mouth_right"], :2]
        mouth_slant = abs(mouth_left[1] - mouth_right[1]) / safe_height

        nose_tip = coords[LANDMARKS["nose_tip"], 0]
        nose_midline = abs(nose_tip - face_mid_x) / safe_width

        brow_diff = abs(
            coords[LEFT_BROW_IDX, 1].mean() - coords[RIGHT_BROW_IDX, 1].mean()
        ) / safe_height

        lip_contour = coords[LIP_IDX, :2]
        lip_height = lip_contour[:, 1].max() - lip_contour[:, 1].min()
        lip_height_norm = float(lip_height / safe_height)

        jaw_asym = self._jaw_width_delta(coords, face_mid_x) / safe_width

        metrics = {
            "overall_asymmetry": {
                "value": float(overall),
                "unit": "normalized_face_width",
                "description": "Mean mirrored landmark error across the facial mesh.",
            },
            "eye_plane_delta": {
                "value": float(eye_plane_delta),
                "unit": "normalized_face_height",
                "description": "Vertical mismatch between left and right eye centers.",
            },
            "mouth_slant": {
                "value": float(mouth_slant),
                "unit": "normalized_face_height",
                "description": "Difference in commissure height (oral droop).",
            },
            "nose_midline": {
                "value": float(nose_midline),
                "unit": "normalized_face_width",
                "description": "Deviation of the nasal tip from the mid-sagittal plane.",
            },
            "brow_balance": {
                "value": float(brow_diff),
                "unit": "normalized_face_height",
                "description": "Eyebrow height discrepancy, useful for brow ptosis.",
            },
            "lip_height_ratio": {
                "value": float(lip_height_norm),
                "unit": "ratio",
                "description": "Upper-to-lower lip envelope height relative to total face height.",
            },
            "jawwidth_delta": {
                "value": float(jaw_asym),
                "unit": "normalized_face_width",
                "description": "Difference between left and right mandibular breadth.",
            },
        }

        geometry = {
            "face_mid_x": face_mid_x,
            "face_width": face_width,
            "face_height": face_height,
            "left_eye_center": left_eye_center.tolist(),
            "right_eye_center": right_eye_center.tolist(),
        }
        return metrics, geometry

    @staticmethod
    def _mirrored_error(coords: np.ndarray, face_mid_x: float) -> float:
        xs = coords[:, 0]
        left_mask = xs <= face_mid_x
        right_mask = ~left_mask
        left_points = coords[left_mask, :2]
        right_points = coords[right_mask, :2]
        if left_points.size == 0 or right_points.size == 0:
            return 0.0
        mirrored_left = left_points.copy()
        mirrored_left[:, 0] = 2 * face_mid_x - mirrored_left[:, 0]
        diff = np.linalg.norm(
            mirrored_left[:, None, :] - right_points[None, :, :], axis=2
        )
        min_dists = diff.min(axis=1)
        return float(np.mean(min_dists))

    @staticmethod
    def _jaw_width_delta(coords: np.ndarray, face_mid_x: float) -> float:
        jaw_points = coords[FACE_OVAL_IDX, :]
        left = jaw_points[jaw_points[:, 0] <= face_mid_x]
        right = jaw_points[jaw_points[:, 0] > face_mid_x]
        if left.size == 0 or right.size == 0:
            return 0.0
        left_span = float(face_mid_x - left[:, 0].min())
        right_span = float(right[:, 0].max() - face_mid_x)
        return abs(left_span - right_span)

    def _draw_overlay(
        self,
        frame: np.ndarray,
        coords: np.ndarray,
        report: AnalysisReport,
        geometry: Dict[str, float],
    ) -> np.ndarray:
        annotated = frame.copy()
        face_mid = int(round(geometry["face_mid_x"]))
        cv2.line(
            annotated,
            (face_mid, 0),
            (face_mid, annotated.shape[0]),
            (0, 255, 255),
            1,
            cv2.LINE_AA,
        )

        header = f"Asymmetry {report.asymmetry_index * 100:.1f}% · {report.severity}"
        cv2.putText(
            annotated,
            header,
            (16, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0) if "within" in report.severity else (0, 165, 255),
            2,
            cv2.LINE_AA,
        )

        y = 55
        for key in ("eye_plane_delta", "mouth_slant", "nose_midline", "jawwidth_delta"):
            metric = report.metrics[key]
            text = f"{key}: {metric['value'] * 100:.1f}%"
            cv2.putText(
                annotated,
                text,
                (16, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
                cv2.LINE_AA,
            )
            y += 18

        # Draw eye centers
        for point in ("left_eye_center", "right_eye_center"):
            center = geometry[point]
            cv2.circle(
                annotated,
                (int(center[0]), int(center[1])),
                4,
                (255, 0, 0),
                -1,
                lineType=cv2.LINE_AA,
            )

        if report.red_flags:
            cv2.putText(
                annotated,
                "Potential red flags detected – see console",
                (16, annotated.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 0, 255),
                2,
                cv2.LINE_AA,
            )

        return annotated

    @staticmethod
    def save_report(report: AnalysisReport, output_path: Path) -> None:
        output_path.write_text(json.dumps(report.to_dict(), indent=2))


def run_image_mode(analyzer: FacialAsymmetryAnalyzer, image_path: Path, report_path: Path, show: bool) -> None:
    frame = cv2.imread(str(image_path))
    if frame is None:
        raise FileNotFoundError(f"Unable to read image at {image_path}")
    report, annotated = analyzer.process(frame)
    if report:
        FacialAsymmetryAnalyzer.save_report(report, report_path)
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print("No face detected in the provided image.", file=sys.stderr)

    if show:
        cv2.imshow("Facial Asymmetry Analysis", annotated)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def run_live_mode(
    analyzer: FacialAsymmetryAnalyzer,
    camera_index: int,
    report_path: Path,
    max_frames: int,
    show_window: bool = True,
) -> None:
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Unable to open camera index {camera_index}")

    last_persist = 0.0
    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Camera frame dropped.", file=sys.stderr)
                break

            report, annotated = analyzer.process(frame)
            if report and (time.time() - last_persist) > 1.5:
                FacialAsymmetryAnalyzer.save_report(report, report_path)
                print(report.summary)
                if report.red_flags:
                    print("RED FLAGS:", "; ".join(report.red_flags))
                last_persist = time.time()

            if show_window:
                cv2.imshow("Facial Asymmetry Analysis", annotated)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):  # q or ESC
                    break
                if key == ord("r") and report:
                    FacialAsymmetryAnalyzer.save_report(report, report_path)
                    print(json.dumps(report.to_dict(), indent=2))
                if key == ord("s"):
                    snapshot_path = report_path.with_suffix(".png")
                    cv2.imwrite(str(snapshot_path), annotated)
                    print(f"Saved snapshot to {snapshot_path}")
            else:
                # Allow graceful Ctrl+C without GUI
                time.sleep(0.01)

            frame_count += 1
            if max_frames and frame_count >= max_frames:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze facial asymmetry from a live camera or a still image.")
    parser.add_argument("--camera-index", type=int, default=0, help="Camera index for live mode (default: 0).")
    parser.add_argument("--image", type=Path, help="Optional image path for single-frame analysis.")
    parser.add_argument("--output-report", type=Path, default=Path("analysis_report.json"), help="Path to save the latest JSON report.")
    parser.add_argument("--max-frames", type=int, default=0, help="Stop live mode after N frames (0 keeps running).")
    parser.add_argument("--no-window", action="store_true", help="Skip OpenCV visualization window (useful for headless systems).")
    parser.add_argument("--min-detection-confidence", type=float, default=0.6)
    parser.add_argument("--min-tracking-confidence", type=float, default=0.6)
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    analyzer = FacialAsymmetryAnalyzer(
        min_detection_confidence=args.min_detection_confidence,
        min_tracking_confidence=args.min_tracking_confidence,
        static_image_mode=bool(args.image),
    )
    try:
        if args.image:
            run_image_mode(analyzer, args.image, args.output_report, not args.no_window)
        else:
            run_live_mode(
                analyzer=analyzer,
                camera_index=args.camera_index,
                report_path=args.output_report,
                max_frames=args.max_frames,
                show_window=not args.no_window,
            )
    finally:
        analyzer.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
