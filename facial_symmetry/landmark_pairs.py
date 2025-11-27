"""Reference landmark pair definitions for MediaPipe FaceMesh."""

from __future__ import annotations

from typing import List, Tuple

# Each tuple represents a (left_index, right_index) pair from the MediaPipe
# FaceMesh topology. These indices focus on key facial regions (eyes, brows,
# nose base, lips, and jawline) that are typically symmetrical and useful for
# assessing deviations.
SYMMETRIC_LANDMARK_PAIRS: List[Tuple[int, int]] = [
    (33, 263),   # left/right outer eye corners
    (133, 362),  # left/right inner eye corners
    (130, 359),  # left/right upper eyelid
    (145, 374),  # left/right lower eyelid
    (70, 300),   # eyebrows
    (105, 334),  # eyebrows inner
    (107, 336),  # eyebrows arch
    (46, 276),   # upper cheekbone
    (53, 283),   # mid cheek
    (65, 295),   # lower cheek
    (118, 347),  # nose wings
    (50, 280),   # nasolabial fold
    (61, 291),   # mouth corners
    (78, 308),   # upper lip
    (14, 14),    # chin center (paired to itself to anchor)
    (172, 397),  # jawline near chin
    (136, 365),  # lower eyelid inner
    (123, 352),  # upper cheek near eyes
    (205, 425),  # forehead
]

# Landmark indices that approximate the midline along the nose/chin ridge.
MIDLINE_LANDMARKS: Tuple[int, ...] = (
    1,   # tip of the nose
    4,   # philtrum
    9,   # chin
    94,  # forehead center
    197, # nasal bridge
)
