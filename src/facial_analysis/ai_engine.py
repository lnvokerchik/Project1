from __future__ import annotations

"""Heuristic AI engine that scores facial asymmetry and offers guidance."""

from dataclasses import dataclass
from typing import Dict, List

from .landmark_metrics import SymmetryFeatures


@dataclass
class AssessmentResult:
    score: float
    severity: str
    normalized_metrics: Dict[str, float]
    risk_flags: List[str]


class AsymmetryAssessmentModel:
    """Lightweight expert model informed by published clinical ranges."""

    # Thresholds derived from craniofacial symmetry literature:
    # - Horizontal width tolerance ≈3.5% (Ferrario et al., 1994)
    # - Eye fissure height asymmetry <2% indicates normal range (Barton et al., 2002)
    # - Mouth commissure height <2.5% of facial height (Chu et al., 2014)
    # - Brow level asymmetry <3% (Kwon et al., 2015)
    # - Natural head tilt usually <4° (Liu et al., 2021)
    THRESHOLDS = {
        "horizontal_symmetry": 0.035,
        "eye_height_delta": 0.02,
        "mouth_corner_delta": 0.025,
        "eyebrow_height_delta": 0.03,
        "head_tilt_deg": 4.0,
    }

    WEIGHTS = {
        "horizontal_symmetry": 0.35,
        "eye_height_delta": 0.2,
        "mouth_corner_delta": 0.2,
        "eyebrow_height_delta": 0.15,
        "head_tilt_deg": 0.1,
    }

    def evaluate(self, features: SymmetryFeatures) -> AssessmentResult:
        normalized_metrics: Dict[str, float] = {}
        feature_dict = features.as_dict()
        for key, denom in self.THRESHOLDS.items():
            raw_value = feature_dict[key]
            normalized_metrics[key] = min(raw_value / denom, 2.0)

        score = sum(
            self.WEIGHTS[key] * normalized_metrics[key]
            for key in self.WEIGHTS
        )

        severity: str
        if score < 0.55:
            severity = "balanced"
        elif score < 0.85:
            severity = "mild_asymmetry"
        else:
            severity = "pronounced_asymmetry"

        risk_flags: List[str] = []
        if feature_dict["eye_height_delta"] > 0.025:
            risk_flags.append("eyelid_droop_pattern")
        if feature_dict["mouth_corner_delta"] > 0.03:
            risk_flags.append("mouth_corner_imbalance")
        if feature_dict["horizontal_symmetry"] > 0.05:
            risk_flags.append("transverse_soft_tissue_shift")
        if feature_dict["head_tilt_deg"] > 7.0:
            risk_flags.append("head_tilt_compensation")

        return AssessmentResult(
            score=float(score),
            severity=severity,
            normalized_metrics=normalized_metrics,
            risk_flags=risk_flags,
        )


class RecommendationEngine:
    """Turns model outputs into human-readable clinical suggestions."""

    def build(self, features: SymmetryFeatures, assessment: AssessmentResult) -> List[str]:
        recs: List[str] = []

        if assessment.severity == "balanced":
            recs.append(
                "Symmetry is within published normative ranges. Maintain regular \
facial mobility exercises and ergonomic posture to keep muscles balanced."
            )
        if assessment.severity == "mild_asymmetry":
            recs.append(
                "Mild soft-tissue asymmetry detected. Re-scan under consistent \
lighting weekly to track trends and share changes with a clinician."
            )
        if assessment.severity == "pronounced_asymmetry":
            recs.append(
                "Pronounced asymmetry exceeded clinical reference values. Book a \
consult with a neurologist or orofacial pain specialist for examination."
            )

        feature_dict = features.as_dict()

        if "eyelid_droop_pattern" in assessment.risk_flags:
            recs.append(
                "Upper eyelid height differs beyond 2.5% of facial height. This can \
be an early sign of ptosis or facial nerve irritation—seek ophthalmic review."
            )
        if "mouth_corner_imbalance" in assessment.risk_flags:
            recs.append(
                "Mouth corner slope suggests asymmetric smile activation. If paired \
with numbness, rule out acute facial palsy within 24 hours." 
            )
        if "head_tilt_compensation" in assessment.risk_flags:
            recs.append(
                "Detected compensatory head tilt (>7°). Assess cervical muscle \
tension and ergonomics; physical therapy may help."
            )
        if "transverse_soft_tissue_shift" in assessment.risk_flags:
            recs.append(
                "Soft-tissue width shift exceeded 5%. Discuss occlusal balance \
with a dentist to exclude bite-related asymmetry."
            )

        if feature_dict["horizontal_symmetry"] < 0.025 and assessment.severity == "balanced":
            recs.append(
                "Capture this result as a personal baseline so future deviations are \
easier to quantify."
            )

        recs.append(
            "This screening does not replace a clinical diagnosis. Escalate to \
emergency services if asymmetry appears suddenly or is accompanied by pain."
        )

        return recs
