"""Camera application for real-time facial asymmetry analysis."""

from __future__ import annotations

import argparse
from typing import Optional, Sequence

import cv2
import mediapipe as mp

from .asymmetry_analyzer import AsymmetryAnalyzer, AsymmetryResult, PairScore


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Analyze facial asymmetry from a live camera stream."
    )
    parser.add_argument("--camera", type=int, default=0, help="Camera index to open.")
    parser.add_argument(
        "--width", type=int, default=1280, help="Target capture width (pixels)."
    )
    parser.add_argument(
        "--height", type=int, default=720, help="Target capture height (pixels)."
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.18,
        help="Asymmetry threshold for flagging abnormalities.",
    )
    parser.add_argument(
        "--smoothing",
        type=float,
        default=0.65,
        help="Exponential smoothing factor for the score (0 disables).",
    )
    parser.add_argument(
        "--no-mirror",
        action="store_true",
        help="Disable mirroring so the feed matches camera perspective.",
    )
    return parser


def _status_color(status: str) -> tuple[int, int, int]:
    return (0, 200, 0) if status == "NORMAL" else (0, 0, 255)


def _draw_overlay_text(frame, lines, color):
    x, y = 18, 30
    for line in lines:
        cv2.putText(
            frame,
            line,
            (x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2,
            cv2.LINE_AA,
        )
        y += 24


def _draw_midline(frame, midline_x: float, color):
    height, width, _ = frame.shape
    x_pos = int(midline_x * width)
    cv2.line(frame, (x_pos, 0), (x_pos, height), color, 1, cv2.LINE_AA)


def _draw_pair_guides(frame, landmarks, breakdown: Sequence[PairScore], color):
    height, width, _ = frame.shape
    for pair_score in breakdown[:4]:
        left_idx, right_idx = pair_score.pair
        left = landmarks[left_idx]
        right = landmarks[right_idx]
        left_pt = (int(left.x * width), int(left.y * height))
        right_pt = (int(right.x * width), int(right.y * height))
        cv2.circle(frame, left_pt, 3, color, -1, cv2.LINE_AA)
        cv2.circle(frame, right_pt, 3, color, -1, cv2.LINE_AA)
        cv2.line(frame, left_pt, right_pt, color, 1, cv2.LINE_AA)


def _render_metrics(
    frame,
    analyzer: AsymmetryAnalyzer,
    metrics: Optional[AsymmetryResult],
    landmarks,
) -> None:
    if metrics is None or landmarks is None:
        _draw_overlay_text(
            frame,
            [
                "No face detected.",
                "Face the camera and ensure good lighting.",
                "Press 'q' to exit.",
            ],
            (0, 200, 255),
        )
        return

    color = _status_color(metrics.status)
    _draw_midline(frame, analyzer.estimate_midline_x(landmarks), color)
    _draw_pair_guides(frame, landmarks, metrics.pair_breakdown, color)

    severity = metrics.smoothed_score / analyzer.abnormal_threshold
    lines = [
        f"Status: {metrics.status} (x{severity:.2f} of threshold)",
        f"Score: {metrics.smoothed_score:.3f} | raw {metrics.raw_score:.3f}",
        f"H: {metrics.horizontal_component:.3f}  V: {metrics.vertical_component:.3f}",
        "Press 'q' or ESC to exit.",
    ]
    _draw_overlay_text(frame, lines, color)


def main() -> None:
    args = _build_arg_parser().parse_args()
    analyzer = AsymmetryAnalyzer(
        smoothing=args.smoothing,
        abnormal_threshold=args.threshold,
    )

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit(f"Unable to open camera index {args.camera}")

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, args.width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)

    mp_face_mesh = mp.solutions.face_mesh
    drawing_spec = mp.solutions.drawing_utils.DrawingSpec(thickness=1, circle_radius=1)
    contour_style = mp.solutions.drawing_styles.get_default_face_mesh_contours_style()

    with mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    ) as face_mesh:
        metrics: Optional[AsymmetryResult] = None
        landmarks = None

        while True:
            success, frame = cap.read()
            if not success:
                print("Camera frame grab failed, exiting.")
                break

            if not args.no_mirror:
                frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb_frame.flags.writeable = False
            results = face_mesh.process(rgb_frame)
            rgb_frame.flags.writeable = True

            if results.multi_face_landmarks:
                face_landmarks = results.multi_face_landmarks[0]
                landmarks = face_landmarks.landmark
                metrics = analyzer.analyze(landmarks)
                mp.solutions.drawing_utils.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=mp_face_mesh.FACEMESH_CONTOURS,
                    landmark_drawing_spec=drawing_spec,
                    connection_drawing_spec=contour_style,
                )
            else:
                metrics = None
                landmarks = None

            _render_metrics(frame, analyzer, metrics, landmarks)
            cv2.imshow("Facial Asymmetry Analyzer", frame)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
