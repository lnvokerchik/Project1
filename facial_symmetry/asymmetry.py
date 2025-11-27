"""Facial asymmetry scoring logic built on top of MediaPipe FaceMesh."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import cv2
import numpy as np
import mediapipe as mp

from .landmark_pairs import MIDLINE_LANDMARKS, SYMMETRIC_LANDMARK_PAIRS


@dataclass
class AsymmetryResult:
    """Container for symmetry analysis outputs."""

    score: float
    normalized_score: float
    threshold: float
    is_abnormal: bool
    status_text: str
    midline_x: float
    pair_errors: List[Tuple[int, int, float]]
    pixel_landmarks: np.ndarray


class FacialAsymmetryAnalyzer:
    """Analyze a single video frame for facial asymmetry deviations."""

    def __init__(
        self,
        *,
        threshold: float = 6.5,
        max_num_faces: int = 1,
        detection_confidence: float = 0.7,
        tracking_confidence: float = 0.7,
        landmark_pairs: Optional[Sequence[Tuple[int, int]]] = None,
    ) -> None:
        self.threshold = threshold
        self._landmark_pairs: Sequence[Tuple[int, int]] = (
            landmark_pairs if landmark_pairs is not None else SYMMETRIC_LANDMARK_PAIRS
        )
        self._face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=max_num_faces,
            refine_landmarks=True,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

    def analyze(self, frame: np.ndarray) -> Optional[AsymmetryResult]:
        """Return an AsymmetryResult for the provided BGR frame."""
        if frame is None or frame.size == 0:
            return None

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._face_mesh.process(frame_rgb)
        if not results.multi_face_landmarks:
            return None

        frame_height, frame_width = frame.shape[:2]
        landmarks = results.multi_face_landmarks[0].landmark
        coords = np.array([(lm.x, lm.y, lm.z) for lm in landmarks], dtype=np.float32)

        face_width = float(coords[:, 0].max() - coords[:, 0].min())
        if face_width <= 0.0:
            face_width = 1e-6

        midline_x = float(np.mean(coords[list(MIDLINE_LANDMARKS), 0]))
        pair_errors: List[Tuple[int, int, float]] = []

        for left_idx, right_idx in self._landmark_pairs:
            left = coords[left_idx]
            right = coords[right_idx]
            mirrored_right_x = (2 * midline_x) - right[0]
            diff = np.array(
                [left[0] - mirrored_right_x, left[1] - right[1], left[2] - right[2]],
                dtype=np.float32,
            )
            error = float(np.linalg.norm(diff))
            pair_errors.append((left_idx, right_idx, error))

        mean_error = float(np.mean([err for _, _, err in pair_errors])) if pair_errors else 0.0
        normalized_score = (mean_error / face_width) * 100.0
        is_abnormal = normalized_score > self.threshold
        status_text = (
            "Potential abnormality detected" if is_abnormal else "Symmetry within expected range"
        )

        pixel_landmarks = np.stack(
            [coords[:, 0] * frame_width, coords[:, 1] * frame_height],
            axis=1,
            dtype=np.float32,
        )

        return AsymmetryResult(
            score=mean_error,
            normalized_score=normalized_score,
            threshold=self.threshold,
            is_abnormal=is_abnormal,
            status_text=status_text,
            midline_x=midline_x * frame_width,
            pair_errors=pair_errors,
            pixel_landmarks=pixel_landmarks,
        )

    def close(self) -> None:
        """Release the underlying MediaPipe resources."""
        if self._face_mesh:
            self._face_mesh.close()
            self._face_mesh = None

    def __del__(self) -> None:  # pragma: no cover - defensive cleanup
        try:
            self.close()
        except Exception:
            pass
