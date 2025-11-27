"""Entry point for the real-time facial asymmetry analyzer."""

from __future__ import annotations

import argparse
import sys

from facial_symmetry import FacialAsymmetryAnalyzer, LiveCameraAnalyzer


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Analyze facial asymmetry in real time using MediaPipe FaceMesh. "
            "The tool compares mirrored facial landmarks and flags potential abnormalities."
        )
    )
    parser.add_argument("--camera-index", type=int, default=0, help="Webcam index (default: 0).")
    parser.add_argument(
        "--threshold",
        type=float,
        default=6.5,
        help="Percentage asymmetry threshold for flagging abnormalities (default: 6.5).",
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Run analysis without opening a window (console updates only).",
    )
    parser.add_argument(
        "--status-interval",
        type=float,
        default=1.0,
        help="Seconds between console status updates (default: 1s).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    analyzer = FacialAsymmetryAnalyzer(threshold=args.threshold)
    camera = LiveCameraAnalyzer(
        camera_index=args.camera_index,
        display=not args.no_display,
        status_interval=args.status_interval,
        analyzer=analyzer,
    )
    try:
        camera.run()
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    except Exception as exc:  # pragma: no cover - CLI safety net
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
