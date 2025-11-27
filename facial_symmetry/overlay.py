"""Helpers for rendering asymmetry diagnostics on video frames."""

from __future__ import annotations

import cv2
import numpy as np

from .asymmetry import AsymmetryResult


def draw_overlay(
    frame: np.ndarray,
    result: AsymmetryResult,
) -> np.ndarray:
    """Augment the frame with landmarks, midline and status text."""
    if frame is None or result is None:
        return frame

    output = frame.copy()
    height, width = output.shape[:2]

    # Draw the facial midline
    mid_x = int(result.midline_x)
    cv2.line(output, (mid_x, 0), (mid_x, height), (255, 255, 0), 1, cv2.LINE_AA)

    face_width_norm = (
        (result.pixel_landmarks[:, 0].max() - result.pixel_landmarks[:, 0].min()) / max(width, 1)
    )
    face_width_norm = max(face_width_norm, 1e-6)

    for left_idx, right_idx, error in result.pair_errors:
        left_pt = tuple(result.pixel_landmarks[left_idx].astype(int))
        right_pt = tuple(result.pixel_landmarks[right_idx].astype(int))
        error_percent = (error / face_width_norm) * 100.0

        if error_percent > result.threshold:
            color = (0, 0, 255)  # red
        elif error_percent > result.threshold * 0.5:
            color = (0, 165, 255)  # orange
        else:
            color = (0, 200, 0)  # green

        cv2.line(output, left_pt, right_pt, color, 1, cv2.LINE_AA)
        cv2.circle(output, left_pt, 2, color, -1, cv2.LINE_AA)
        cv2.circle(output, right_pt, 2, color, -1, cv2.LINE_AA)

    status = f"{result.status_text} ({result.normalized_score:.2f}% > {result.threshold:.2f}%)"
    cv2.rectangle(output, (10, 10), (width - 10, 60), (0, 0, 0), -1)
    cv2.putText(
        output,
        status,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        output,
        "Press 'q' or ESC to exit",
        (20, height - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (200, 200, 200),
        1,
        cv2.LINE_AA,
    )

    return output
