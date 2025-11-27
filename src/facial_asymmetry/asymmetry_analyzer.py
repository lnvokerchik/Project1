"""Utilities for estimating facial asymmetry from mediapipe landmarks."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean
from typing import Iterable, List, Sequence, Tuple


@dataclass(frozen=True)
class PairScore:
    """Detailed breakdown for a single symmetric landmark pair."""

    pair: Tuple[int, int]
    horizontal_delta: float
    vertical_delta: float


@dataclass(frozen=True)
class AsymmetryResult:
    """Aggregate asymmetry metrics for a frame."""

    raw_score: float
    smoothed_score: float
    horizontal_component: float
    vertical_component: float
    status: str
    pair_breakdown: Sequence[PairScore]


class AsymmetryAnalyzer:
    """Compute an asymmetry score using mirrored landmark pairs."""

    # Landmarks near the facial midline (nose bridge, philtrum, chin).
    MIDLINE_LANDMARKS: Tuple[int, ...] = (
        1,
        4,
        9,
        94,
        97,
        168,
        197,
        5,
        6,
    )

    # Selected symmetric landmark pairs (left, right).
    SYMMETRIC_PAIRS: Tuple[Tuple[int, int], ...] = (
        (33, 263),  # outer eye corners
        (133, 362),  # inner eye corners
        (159, 386),  # upper eyelids
        (145, 374),  # lower eyelids
        (61, 291),  # mouth corners
        (78, 308),  # upper lip
        (87, 317),  # lower lip
        (50, 280),  # cheeks
        (123, 352),  # brow inner
        (46, 276),  # brow outer
        (205, 425),  # jawline mid
        (102, 331),  # cheekbone
    )

    def __init__(
        self,
        *,
        horizontal_weight: float = 0.7,
        vertical_weight: float = 0.3,
        smoothing: float = 0.65,
        abnormal_threshold: float = 0.18,
    ) -> None:
        if not 0 <= smoothing < 1:
            raise ValueError("smoothing must be within [0, 1)")
        if horizontal_weight + vertical_weight == 0:
            raise ValueError("weight sum must be > 0")

        total = horizontal_weight + vertical_weight
        self.horizontal_weight = horizontal_weight / total
        self.vertical_weight = vertical_weight / total
        self.smoothing = smoothing
        self.abnormal_threshold = abnormal_threshold
        self._smoothed_score: float | None = None

    @staticmethod
    def _mean(values: Iterable[float]) -> float:
        filtered = [v for v in values if v is not None]
        return fmean(filtered) if filtered else 0.0

    def estimate_midline_x(self, landmarks: Sequence) -> float:
        xs: List[float] = []
        for idx in self.MIDLINE_LANDMARKS:
            if idx < len(landmarks):
                xs.append(landmarks[idx].x)
        return fmean(xs) if xs else 0.5

    def analyze(self, landmarks: Sequence) -> AsymmetryResult:
        if not landmarks:
            raise ValueError("No landmarks supplied")

        mid_x = self.estimate_midline_x(landmarks)
        pair_scores: List[PairScore] = []
        horizontal_components: List[float] = []
        vertical_components: List[float] = []

        for left_idx, right_idx in self.SYMMETRIC_PAIRS:
            if left_idx >= len(landmarks) or right_idx >= len(landmarks):
                continue
            left = landmarks[left_idx]
            right = landmarks[right_idx]

            horizontal = abs(abs(left.x - mid_x) - abs(right.x - mid_x))
            vertical = abs(left.y - right.y)

            horizontal_components.append(horizontal)
            vertical_components.append(vertical)
            pair_scores.append(
                PairScore(
                    pair=(left_idx, right_idx),
                    horizontal_delta=horizontal,
                    vertical_delta=vertical,
                )
            )

        horizontal_component = self._mean(horizontal_components)
        vertical_component = self._mean(vertical_components)
        raw_score = (
            horizontal_component * self.horizontal_weight
            + vertical_component * self.vertical_weight
        )

        if self._smoothed_score is None:
            self._smoothed_score = raw_score
        else:
            self._smoothed_score = (
                self.smoothing * self._smoothed_score
                + (1 - self.smoothing) * raw_score
            )

        status = "ABNORMAL" if self._smoothed_score >= self.abnormal_threshold else "NORMAL"

        return AsymmetryResult(
            raw_score=raw_score,
            smoothed_score=self._smoothed_score,
            horizontal_component=horizontal_component,
            vertical_component=vertical_component,
            status=status,
            pair_breakdown=pair_scores,
        )
