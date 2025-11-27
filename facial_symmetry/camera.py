"""Camera loop that streams frames through the asymmetry analyzer."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Optional

import cv2

from .asymmetry import AsymmetryResult, FacialAsymmetryAnalyzer
from .overlay import draw_overlay


@dataclass
class LiveCameraAnalyzer:
    """Capture frames from a webcam and annotate asymmetry in real time."""

    camera_index: int = 0
    display: bool = True
    status_interval: float = 1.0
    analyzer: FacialAsymmetryAnalyzer = field(default_factory=FacialAsymmetryAnalyzer)
    window_name: str = "Facial Asymmetry Scanner"

    def run(self) -> None:
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            raise RuntimeError(
                f"Unable to open camera index {self.camera_index}. "
                "Ensure a webcam is connected and not used by another program."
            )

        last_status_time = 0.0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    raise RuntimeError("Camera frame could not be read.")

                analysis = self.analyzer.analyze(frame)
                annotated = draw_overlay(frame, analysis) if analysis else frame

                now = time.time()
                if analysis and now - last_status_time >= self.status_interval:
                    last_status_time = now
                    self._print_status(analysis)

                if not self.display:
                    continue

                cv2.imshow(self.window_name, annotated)
                key = cv2.waitKey(1) & 0xFF
                if key in (27, ord("q")):
                    break
        finally:
            cap.release()
            self.analyzer.close()
            if self.display:
                cv2.destroyAllWindows()

    @staticmethod
    def _print_status(result: AsymmetryResult) -> None:
        print(
            f"[FacialAsymmetry] Score={result.normalized_score:.2f}% "
            f"(threshold {result.threshold:.2f}%) -> {result.status_text}"
        )
