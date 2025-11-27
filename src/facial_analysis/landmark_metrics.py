from __future__ import annotations

"""Utilities for extracting symmetry features from MediaPipe landmarks."""

from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple

import numpy as np

# Selected landmark indices follow the MediaPipe FaceMesh topology.
# The symmetrical pairs and thresholds are informed by craniofacial
# anthropometry research (e.g., Ferrario et al., 1994; Kwon et al., 2015).

SYMMETRICAL_PAIRS: Sequence[Tuple[int, int]] = (
    (33, 263),  # outer eye corners
    (133, 362),  # inner eye corners
    (70, 300),  # mid cheeks
    (61, 291),  # mouth corners
    (78, 308),  # upper lip points
    (80, 310),  # lower lip points
    (172, 397),  # jawline reference
    (234, 454),  # zygomatic arch
    (36, 266),  # brow ridge
    (46, 276),  # mid brow
)

CENTRAL_LINE_POINTS: Sequence[int] = (1, 2, 4, 5, 9, 94, 164, 199)
LEFT_EYE_POINTS: Sequence[int] = (33, 133, 159, 145, 153, 154, 155)
RIGHT_EYE_POINTS: Sequence[int] = (263, 362, 386, 374, 380, 381, 382)
LEFT_BROW_POINTS: Sequence[int] = (52, 53, 65, 55)
RIGHT_BROW_POINTS: Sequence[int] = (282, 283, 295, 285)
MOUTH_CORNERS: Tuple[int, int] = (61, 291)


@dataclass
class SymmetryFeatures:
    """Normalized facial asymmetry measurements."""

    horizontal_symmetry: float
    eye_height_delta: float
    mouth_corner_delta: float
    eyebrow_height_delta: float
    head_tilt_deg: float
    pair_diffs: List[float]
    face_width: float
    face_height: float

    def as_dict(self) -> dict:
        return {
            "horizontal_symmetry": self.horizontal_symmetry,
            "eye_height_delta": self.eye_height_delta,
            "mouth_corner_delta": self.mouth_corner_delta,
            "eyebrow_height_delta": self.eyebrow_height_delta,
            "head_tilt_deg": self.head_tilt_deg,
        }


def _landmarks_to_np(landmarks: Iterable) -> np.ndarray:
    """Convert MediaPipe face landmarks into an Nx3 numpy array."""

    coords = [(lm.x, lm.y, lm.z) for lm in landmarks]
    if not coords:
        raise ValueError("No landmarks provided")
    return np.asarray(coords, dtype=np.float32)


def _normalized_distance(value: float, span: float) -> float:
    span = max(span, 1e-5)
    return float(abs(value) / span)


def _mean_point(coords: np.ndarray, indices: Sequence[int]) -> np.ndarray:
    return coords[np.array(indices)].mean(axis=0)


def extract_features(landmarks: Iterable) -> SymmetryFeatures:
    """Compute symmetry features from a FaceMesh landmark list."""

    coords = _landmarks_to_np(landmarks)
    face_width = float(coords[:, 0].max() - coords[:, 0].min())
    face_height = float(coords[:, 1].max() - coords[:, 1].min())

    midline_x = float(coords[np.array(CENTRAL_LINE_POINTS), 0].mean())

    pair_diffs: List[float] = []
    for left_idx, right_idx in SYMMETRICAL_PAIRS:
        left_dist = abs(coords[left_idx, 0] - midline_x)
        right_dist = abs(coords[right_idx, 0] - midline_x)
        pair_diffs.append(abs(left_dist - right_dist))

    horizontal_symmetry = float(np.mean(pair_diffs)) if pair_diffs else 0.0
    horizontal_symmetry = _normalized_distance(horizontal_symmetry, face_width)

    left_eye_center = _mean_point(coords, LEFT_EYE_POINTS)
    right_eye_center = _mean_point(coords, RIGHT_EYE_POINTS)
    eye_height_delta = _normalized_distance(
        left_eye_center[1] - right_eye_center[1], face_height
    )

    mouth_right = coords[MOUTH_CORNERS[0]]
    mouth_left = coords[MOUTH_CORNERS[1]]
    mouth_corner_delta = _normalized_distance(
        mouth_right[1] - mouth_left[1], face_height
    )

    left_brow = _mean_point(coords, LEFT_BROW_POINTS)
    right_brow = _mean_point(coords, RIGHT_BROW_POINTS)
    eyebrow_height_delta = _normalized_distance(
        left_brow[1] - right_brow[1], face_height
    )

    # Eye-plane tilt expressed in degrees for interpretability.
    dy = float(left_eye_center[1] - right_eye_center[1])
    dx = float(left_eye_center[0] - right_eye_center[0])
    head_tilt_deg = abs(np.degrees(np.arctan2(dy, dx)))

    return SymmetryFeatures(
        horizontal_symmetry=horizontal_symmetry,
        eye_height_delta=eye_height_delta,
        mouth_corner_delta=mouth_corner_delta,
        eyebrow_height_delta=eyebrow_height_delta,
        head_tilt_deg=head_tilt_deg,
        pair_diffs=pair_diffs,
        face_width=face_width,
        face_height=face_height,
    )
