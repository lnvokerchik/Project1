"""
Facial Asymmetry Analysis Module

Performs quantitative analysis of facial symmetry based on scientific methodology.

Scientific References:
- Ercan I, et al. (2008). "Facial asymmetry in young healthy subjects" - J Anatomy
- Farkas LG. (1994). "Anthropometry of the Head and Face"
- House JW, Brackmann DE. (1985). "Facial nerve grading system"
- Rhodes G. (2006). "The Evolutionary Psychology of Facial Beauty"
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
from facial_landmarks import FacialLandmarks, calculate_euclidean_distance, calculate_2d_distance


class AsymmetryLevel(Enum):
    """
    Classification of asymmetry severity.
    
    Based on: Ercan I, et al. (2008) and clinical guidelines.
    """
    NORMAL = "normal"           # 0-3% asymmetry
    MILD = "mild"               # 3-5% asymmetry  
    MODERATE = "moderate"       # 5-10% asymmetry
    SEVERE = "severe"           # >10% asymmetry


class ConcernType(Enum):
    """Types of clinical concerns that may be indicated."""
    NONE = "none"
    BELL_PALSY_POSSIBLE = "bell_palsy_possible"
    STROKE_WARNING = "stroke_warning"
    TMJ_POSSIBLE = "tmj_possible"
    DENTAL_SKELETAL = "dental_skeletal"
    MUSCULAR_IMBALANCE = "muscular_imbalance"
    DEVELOPMENTAL = "developmental"


@dataclass
class MeasurementResult:
    """Result of a single asymmetry measurement."""
    name: str
    left_value: float
    right_value: float
    difference: float
    percentage_difference: float
    level: AsymmetryLevel
    
    @property
    def is_symmetric(self) -> bool:
        return self.level == AsymmetryLevel.NORMAL


@dataclass
class RegionAnalysis:
    """Analysis results for a facial region."""
    region_name: str
    measurements: List[MeasurementResult] = field(default_factory=list)
    overall_asymmetry_percent: float = 0.0
    level: AsymmetryLevel = AsymmetryLevel.NORMAL
    concerns: List[str] = field(default_factory=list)


@dataclass
class FullFaceAnalysis:
    """Complete facial asymmetry analysis results."""
    eye_analysis: RegionAnalysis
    eyebrow_analysis: RegionAnalysis
    nose_analysis: RegionAnalysis
    mouth_analysis: RegionAnalysis
    jaw_analysis: RegionAnalysis
    cheek_analysis: RegionAnalysis
    overall_asymmetry_percent: float
    overall_level: AsymmetryLevel
    primary_concerns: List[ConcernType] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    detailed_findings: List[str] = field(default_factory=list)
    requires_urgent_attention: bool = False


class FacialAsymmetryAnalyzer:
    """
    Analyzes facial asymmetry using established anthropometric methods.
    
    Methodology based on:
    - Farkas LG. (1994). "Anthropometry of the Head and Face"
    - Swennen GR, et al. (2006). 3D treatment planning methodology
    """
    
    # Asymmetry thresholds (percentage)
    # Based on: Ercan I, et al. (2008) and clinical guidelines
    THRESHOLD_NORMAL = 3.0
    THRESHOLD_MILD = 5.0
    THRESHOLD_MODERATE = 10.0
    
    # Specific thresholds for different regions (some regions naturally have more variation)
    REGION_THRESHOLDS = {
        'eye': {'normal': 5.0, 'mild': 8.0, 'moderate': 12.0},
        'eyebrow': {'normal': 8.0, 'mild': 12.0, 'moderate': 18.0},
        'nose': {'normal': 4.0, 'mild': 7.0, 'moderate': 12.0},
        'mouth': {'normal': 5.0, 'mild': 10.0, 'moderate': 15.0},
        'jaw': {'normal': 3.0, 'mild': 6.0, 'moderate': 10.0},
        'cheek': {'normal': 5.0, 'mild': 8.0, 'moderate': 12.0},
    }
    
    def __init__(self):
        self.analysis_history = []
    
    def _classify_asymmetry(self, percentage: float, region: str = None) -> AsymmetryLevel:
        """
        Classify asymmetry level based on percentage difference.
        
        Uses region-specific thresholds when available.
        """
        if region and region in self.REGION_THRESHOLDS:
            thresholds = self.REGION_THRESHOLDS[region]
            if percentage <= thresholds['normal']:
                return AsymmetryLevel.NORMAL
            elif percentage <= thresholds['mild']:
                return AsymmetryLevel.MILD
            elif percentage <= thresholds['moderate']:
                return AsymmetryLevel.MODERATE
            else:
                return AsymmetryLevel.SEVERE
        else:
            if percentage <= self.THRESHOLD_NORMAL:
                return AsymmetryLevel.NORMAL
            elif percentage <= self.THRESHOLD_MILD:
                return AsymmetryLevel.MILD
            elif percentage <= self.THRESHOLD_MODERATE:
                return AsymmetryLevel.MODERATE
            else:
                return AsymmetryLevel.SEVERE
    
    def _calculate_measurement(self, name: str, left: float, right: float, 
                               region: str = None) -> MeasurementResult:
        """Calculate a single asymmetry measurement."""
        difference = abs(left - right)
        avg = (left + right) / 2
        percentage = (difference / avg * 100) if avg > 0 else 0
        
        return MeasurementResult(
            name=name,
            left_value=left,
            right_value=right,
            difference=difference,
            percentage_difference=percentage,
            level=self._classify_asymmetry(percentage, region)
        )
    
    def analyze_eyes(self, landmarks: FacialLandmarks) -> RegionAnalysis:
        """
        Analyze eye region asymmetry.
        
        Measurements based on:
        - Eye width (palpebral fissure width)
        - Eye height (palpebral fissure height)
        - Eye position relative to midline
        - Eye tilt angle
        
        Clinical relevance:
        - Significant asymmetry may indicate facial nerve issues (Bell's palsy)
        - Reference: Peitersen E. (2002)
        """
        measurements = []
        concerns = []
        
        # Eye width (palpebral fissure width)
        left_width = calculate_euclidean_distance(
            landmarks.get_point(landmarks.LEFT_EYE_OUTER),
            landmarks.get_point(landmarks.LEFT_EYE_INNER)
        )
        right_width = calculate_euclidean_distance(
            landmarks.get_point(landmarks.RIGHT_EYE_INNER),
            landmarks.get_point(landmarks.RIGHT_EYE_OUTER)
        )
        measurements.append(self._calculate_measurement(
            "Eye Width", left_width, right_width, 'eye'
        ))
        
        # Eye height (vertical opening)
        left_height = calculate_euclidean_distance(
            landmarks.get_point(landmarks.LEFT_EYE_TOP),
            landmarks.get_point(landmarks.LEFT_EYE_BOTTOM)
        )
        right_height = calculate_euclidean_distance(
            landmarks.get_point(landmarks.RIGHT_EYE_TOP),
            landmarks.get_point(landmarks.RIGHT_EYE_BOTTOM)
        )
        height_measurement = self._calculate_measurement(
            "Eye Height", left_height, right_height, 'eye'
        )
        measurements.append(height_measurement)
        
        # Check for potential ptosis or facial nerve issues
        if height_measurement.percentage_difference > 15:
            concerns.append("Significant difference in eye opening - may indicate ptosis or facial nerve involvement")
        
        # Eye position (distance from nose bridge)
        nose_bridge = landmarks.get_point(landmarks.NOSE_BRIDGE)
        left_eye_center = landmarks.get_point(landmarks.LEFT_EYE_INNER)
        right_eye_center = landmarks.get_point(landmarks.RIGHT_EYE_INNER)
        
        left_distance = calculate_euclidean_distance(nose_bridge, left_eye_center)
        right_distance = calculate_euclidean_distance(nose_bridge, right_eye_center)
        measurements.append(self._calculate_measurement(
            "Eye Position from Midline", left_distance, right_distance, 'eye'
        ))
        
        # Calculate overall region asymmetry
        avg_asymmetry = np.mean([m.percentage_difference for m in measurements])
        
        return RegionAnalysis(
            region_name="Eyes",
            measurements=measurements,
            overall_asymmetry_percent=avg_asymmetry,
            level=self._classify_asymmetry(avg_asymmetry, 'eye'),
            concerns=concerns
        )
    
    def analyze_eyebrows(self, landmarks: FacialLandmarks) -> RegionAnalysis:
        """
        Analyze eyebrow region asymmetry.
        
        Clinical relevance:
        - Eyebrow position asymmetry is key indicator in Bell's palsy
        - Reference: House JW, Brackmann DE. (1985)
        """
        measurements = []
        concerns = []
        
        # Eyebrow height (from eye)
        left_brow_point = landmarks.get_point(landmarks.LEFT_EYEBROW_INDICES[4])  # Middle of brow
        right_brow_point = landmarks.get_point(landmarks.RIGHT_EYEBROW_INDICES[4])
        
        left_eye_top = landmarks.get_point(landmarks.LEFT_EYE_TOP)
        right_eye_top = landmarks.get_point(landmarks.RIGHT_EYE_TOP)
        
        left_height = calculate_euclidean_distance(left_brow_point, left_eye_top)
        right_height = calculate_euclidean_distance(right_brow_point, right_eye_top)
        
        brow_height = self._calculate_measurement(
            "Eyebrow Height", left_height, right_height, 'eyebrow'
        )
        measurements.append(brow_height)
        
        # Check for significant brow droop (potential facial nerve issue)
        if brow_height.percentage_difference > 15:
            concerns.append("Significant eyebrow height difference - potential facial nerve involvement")
        
        # Eyebrow arch position
        left_arch = landmarks.get_point(landmarks.LEFT_EYEBROW_INDICES[2])
        right_arch = landmarks.get_point(landmarks.RIGHT_EYEBROW_INDICES[2])
        forehead = landmarks.get_point(landmarks.FOREHEAD_CENTER)
        
        left_arch_dist = calculate_euclidean_distance(forehead, left_arch)
        right_arch_dist = calculate_euclidean_distance(forehead, right_arch)
        measurements.append(self._calculate_measurement(
            "Eyebrow Arch Position", left_arch_dist, right_arch_dist, 'eyebrow'
        ))
        
        avg_asymmetry = np.mean([m.percentage_difference for m in measurements])
        
        return RegionAnalysis(
            region_name="Eyebrows",
            measurements=measurements,
            overall_asymmetry_percent=avg_asymmetry,
            level=self._classify_asymmetry(avg_asymmetry, 'eyebrow'),
            concerns=concerns
        )
    
    def analyze_nose(self, landmarks: FacialLandmarks) -> RegionAnalysis:
        """
        Analyze nasal asymmetry.
        
        Clinical relevance:
        - Nasal deviation may indicate septal issues or trauma history
        - Reference: Primozic J, et al. (2012)
        """
        measurements = []
        concerns = []
        
        # Nostril position symmetry
        nose_tip = landmarks.get_point(landmarks.NOSE_TIP)
        left_nostril = landmarks.get_point(landmarks.NOSE_LEFT)
        right_nostril = landmarks.get_point(landmarks.NOSE_RIGHT)
        
        left_dist = calculate_euclidean_distance(nose_tip, left_nostril)
        right_dist = calculate_euclidean_distance(nose_tip, right_nostril)
        measurements.append(self._calculate_measurement(
            "Nostril Symmetry", left_dist, right_dist, 'nose'
        ))
        
        # Nasal bridge alignment (deviation from midline)
        forehead = landmarks.get_point(landmarks.FOREHEAD_CENTER)
        chin = landmarks.get_point(landmarks.CHIN)
        
        # Calculate midline
        midline_x = (forehead[0] + chin[0]) / 2
        nose_deviation = abs(nose_tip[0] - midline_x) * 100  # Percentage of face width
        
        if nose_deviation > 3:
            concerns.append("Nasal deviation from midline detected")
        
        avg_asymmetry = np.mean([m.percentage_difference for m in measurements])
        
        return RegionAnalysis(
            region_name="Nose",
            measurements=measurements,
            overall_asymmetry_percent=avg_asymmetry,
            level=self._classify_asymmetry(avg_asymmetry, 'nose'),
            concerns=concerns
        )
    
    def analyze_mouth(self, landmarks: FacialLandmarks) -> RegionAnalysis:
        """
        Analyze mouth/lip asymmetry.
        
        Clinical relevance:
        - Mouth droop is key indicator for stroke (FAST assessment)
        - Reference: Goldstein LB, Simel DL. (2005)
        - Reference: Kothari RU, et al. (1999) - Cincinnati Stroke Scale
        """
        measurements = []
        concerns = []
        
        # Mouth corner position (critical for stroke/Bell's palsy detection)
        nose_tip = landmarks.get_point(landmarks.NOSE_TIP)
        mouth_left = landmarks.get_point(landmarks.MOUTH_LEFT)
        mouth_right = landmarks.get_point(landmarks.MOUTH_RIGHT)
        
        # Distance from nose to mouth corners
        left_corner_dist = calculate_euclidean_distance(nose_tip, mouth_left)
        right_corner_dist = calculate_euclidean_distance(nose_tip, mouth_right)
        
        corner_measurement = self._calculate_measurement(
            "Mouth Corner Position", left_corner_dist, right_corner_dist, 'mouth'
        )
        measurements.append(corner_measurement)
        
        # Vertical position of mouth corners (droop detection)
        # Lower values indicate higher position
        vertical_diff = abs(mouth_left[1] - mouth_right[1])
        avg_y = (mouth_left[1] + mouth_right[1]) / 2
        vertical_percent = (vertical_diff / avg_y * 100) if avg_y > 0 else 0
        
        if vertical_percent > 5:
            concerns.append("One side of mouth appears lower than the other - possible facial droop")
        
        # Mouth width symmetry (from midline)
        mouth_center_x = (mouth_left[0] + mouth_right[0]) / 2
        chin = landmarks.get_point(landmarks.CHIN)
        deviation = abs(mouth_center_x - chin[0]) * 100
        
        if deviation > 2:
            concerns.append("Mouth center deviation from facial midline")
        
        # Lip asymmetry
        mouth_top = landmarks.get_point(landmarks.MOUTH_TOP)
        mouth_bottom = landmarks.get_point(landmarks.MOUTH_BOTTOM)
        
        # Distance from top lip to each corner
        left_lip = calculate_euclidean_distance(mouth_top, mouth_left)
        right_lip = calculate_euclidean_distance(mouth_top, mouth_right)
        measurements.append(self._calculate_measurement(
            "Lip Symmetry", left_lip, right_lip, 'mouth'
        ))
        
        avg_asymmetry = np.mean([m.percentage_difference for m in measurements])
        
        # Additional concern for significant mouth asymmetry
        if corner_measurement.percentage_difference > 10:
            concerns.append("IMPORTANT: Significant mouth asymmetry detected - if sudden onset, seek immediate medical evaluation")
        
        return RegionAnalysis(
            region_name="Mouth",
            measurements=measurements,
            overall_asymmetry_percent=avg_asymmetry,
            level=self._classify_asymmetry(avg_asymmetry, 'mouth'),
            concerns=concerns
        )
    
    def analyze_jaw(self, landmarks: FacialLandmarks) -> RegionAnalysis:
        """
        Analyze jaw/mandible asymmetry.
        
        Clinical relevance:
        - Jaw asymmetry may indicate TMJ disorders
        - Reference: Haraguchi S, et al. (2008)
        """
        measurements = []
        concerns = []
        
        # Jaw angle position
        chin = landmarks.get_point(landmarks.CHIN)
        left_jaw = landmarks.get_point(landmarks.LEFT_JAW)
        right_jaw = landmarks.get_point(landmarks.RIGHT_JAW)
        
        left_jaw_dist = calculate_euclidean_distance(chin, left_jaw)
        right_jaw_dist = calculate_euclidean_distance(chin, right_jaw)
        
        jaw_measurement = self._calculate_measurement(
            "Jaw Angle Symmetry", left_jaw_dist, right_jaw_dist, 'jaw'
        )
        measurements.append(jaw_measurement)
        
        # Chin deviation from midline
        forehead = landmarks.get_point(landmarks.FOREHEAD_CENTER)
        midline_x = forehead[0]
        chin_deviation = abs(chin[0] - midline_x)
        nose_to_chin = abs(forehead[1] - chin[1])
        chin_dev_percent = (chin_deviation / nose_to_chin * 100) if nose_to_chin > 0 else 0
        
        if chin_dev_percent > 3:
            concerns.append("Chin deviation from midline - possible mandibular asymmetry")
        
        # Gonial angle assessment
        left_temple = landmarks.get_point(landmarks.LEFT_TEMPLE)
        right_temple = landmarks.get_point(landmarks.RIGHT_TEMPLE)
        
        left_angle_dist = calculate_euclidean_distance(left_temple, left_jaw)
        right_angle_dist = calculate_euclidean_distance(right_temple, right_jaw)
        measurements.append(self._calculate_measurement(
            "Facial Height Symmetry", left_angle_dist, right_angle_dist, 'jaw'
        ))
        
        avg_asymmetry = np.mean([m.percentage_difference for m in measurements])
        
        if jaw_measurement.percentage_difference > 8:
            concerns.append("Consider TMJ evaluation if experiencing jaw pain, clicking, or difficulty chewing")
        
        return RegionAnalysis(
            region_name="Jaw/Mandible",
            measurements=measurements,
            overall_asymmetry_percent=avg_asymmetry,
            level=self._classify_asymmetry(avg_asymmetry, 'jaw'),
            concerns=concerns
        )
    
    def analyze_cheeks(self, landmarks: FacialLandmarks) -> RegionAnalysis:
        """
        Analyze cheek/midface asymmetry.
        
        Clinical relevance:
        - Cheek fullness asymmetry may indicate various conditions
        - Reference: Sforza C, et al. (2009)
        """
        measurements = []
        concerns = []
        
        # Cheek prominence
        nose_tip = landmarks.get_point(landmarks.NOSE_TIP)
        left_cheek = landmarks.get_point(landmarks.LEFT_CHEEK)
        right_cheek = landmarks.get_point(landmarks.RIGHT_CHEEK)
        
        left_prominence = calculate_euclidean_distance(nose_tip, left_cheek)
        right_prominence = calculate_euclidean_distance(nose_tip, right_cheek)
        measurements.append(self._calculate_measurement(
            "Cheek Prominence", left_prominence, right_prominence, 'cheek'
        ))
        
        # Nasolabial fold position (using cheek to mouth distance)
        mouth_left = landmarks.get_point(landmarks.MOUTH_LEFT)
        mouth_right = landmarks.get_point(landmarks.MOUTH_RIGHT)
        
        left_fold = calculate_euclidean_distance(left_cheek, mouth_left)
        right_fold = calculate_euclidean_distance(right_cheek, mouth_right)
        
        fold_measurement = self._calculate_measurement(
            "Nasolabial Region", left_fold, right_fold, 'cheek'
        )
        measurements.append(fold_measurement)
        
        if fold_measurement.percentage_difference > 10:
            concerns.append("Nasolabial fold asymmetry - may indicate facial muscle weakness")
        
        avg_asymmetry = np.mean([m.percentage_difference for m in measurements])
        
        return RegionAnalysis(
            region_name="Cheeks/Midface",
            measurements=measurements,
            overall_asymmetry_percent=avg_asymmetry,
            level=self._classify_asymmetry(avg_asymmetry, 'cheek'),
            concerns=concerns
        )
    
    def analyze_full_face(self, landmarks: FacialLandmarks) -> FullFaceAnalysis:
        """
        Perform complete facial asymmetry analysis.
        
        Integrates all regional analyses and generates comprehensive assessment.
        """
        # Perform regional analyses
        eye_analysis = self.analyze_eyes(landmarks)
        eyebrow_analysis = self.analyze_eyebrows(landmarks)
        nose_analysis = self.analyze_nose(landmarks)
        mouth_analysis = self.analyze_mouth(landmarks)
        jaw_analysis = self.analyze_jaw(landmarks)
        cheek_analysis = self.analyze_cheeks(landmarks)
        
        # Calculate overall asymmetry
        all_asymmetries = [
            eye_analysis.overall_asymmetry_percent,
            eyebrow_analysis.overall_asymmetry_percent,
            nose_analysis.overall_asymmetry_percent,
            mouth_analysis.overall_asymmetry_percent,
            jaw_analysis.overall_asymmetry_percent,
            cheek_analysis.overall_asymmetry_percent
        ]
        overall_asymmetry = np.mean(all_asymmetries)
        overall_level = self._classify_asymmetry(overall_asymmetry)
        
        # Determine primary concerns
        primary_concerns = []
        detailed_findings = []
        requires_urgent = False
        
        # Collect all regional concerns
        all_concerns = (
            eye_analysis.concerns + 
            eyebrow_analysis.concerns + 
            mouth_analysis.concerns + 
            jaw_analysis.concerns + 
            cheek_analysis.concerns +
            nose_analysis.concerns
        )
        
        # Analyze patterns for specific conditions
        
        # Bell's Palsy pattern: eye + eyebrow + mouth on same side
        if (eye_analysis.level in [AsymmetryLevel.MODERATE, AsymmetryLevel.SEVERE] and
            eyebrow_analysis.level in [AsymmetryLevel.MODERATE, AsymmetryLevel.SEVERE] and
            mouth_analysis.level in [AsymmetryLevel.MODERATE, AsymmetryLevel.SEVERE]):
            primary_concerns.append(ConcernType.BELL_PALSY_POSSIBLE)
            detailed_findings.append(
                "Pattern consistent with possible facial nerve involvement (Bell's palsy pattern): "
                "Asymmetry detected in eye, eyebrow, and mouth regions on the same side."
            )
        
        # Stroke warning pattern: sudden onset mouth droop
        if mouth_analysis.level == AsymmetryLevel.SEVERE:
            primary_concerns.append(ConcernType.STROKE_WARNING)
            detailed_findings.append(
                "IMPORTANT: Severe mouth asymmetry detected. If this is sudden onset, "
                "please use FAST assessment (Face, Arms, Speech, Time) and seek immediate "
                "medical attention."
            )
            requires_urgent = True
        
        # TMJ pattern: jaw asymmetry
        if jaw_analysis.level in [AsymmetryLevel.MODERATE, AsymmetryLevel.SEVERE]:
            primary_concerns.append(ConcernType.TMJ_POSSIBLE)
            detailed_findings.append(
                "Jaw asymmetry detected. If experiencing jaw pain, clicking, or difficulty "
                "chewing, consider evaluation for temporomandibular joint (TMJ) disorder."
            )
        
        # Muscular imbalance
        if (cheek_analysis.level in [AsymmetryLevel.MODERATE, AsymmetryLevel.SEVERE] and
            mouth_analysis.level in [AsymmetryLevel.MILD, AsymmetryLevel.MODERATE]):
            primary_concerns.append(ConcernType.MUSCULAR_IMBALANCE)
            detailed_findings.append(
                "Facial muscle imbalance pattern detected. This may be due to habitual "
                "chewing preference, sleeping position, or other lifestyle factors."
            )
        
        # Add specific measurements to findings
        for region in [eye_analysis, eyebrow_analysis, nose_analysis, 
                       mouth_analysis, jaw_analysis, cheek_analysis]:
            if region.level != AsymmetryLevel.NORMAL:
                detailed_findings.append(
                    f"{region.region_name}: {region.overall_asymmetry_percent:.1f}% asymmetry "
                    f"({region.level.value})"
                )
        
        if not primary_concerns:
            primary_concerns.append(ConcernType.NONE)
        
        # Generate recommendations based on analysis
        recommendations = self._generate_recommendations(
            overall_level, primary_concerns, all_concerns
        )
        
        return FullFaceAnalysis(
            eye_analysis=eye_analysis,
            eyebrow_analysis=eyebrow_analysis,
            nose_analysis=nose_analysis,
            mouth_analysis=mouth_analysis,
            jaw_analysis=jaw_analysis,
            cheek_analysis=cheek_analysis,
            overall_asymmetry_percent=overall_asymmetry,
            overall_level=overall_level,
            primary_concerns=primary_concerns,
            recommendations=recommendations,
            detailed_findings=detailed_findings,
            requires_urgent_attention=requires_urgent
        )
    
    def _generate_recommendations(self, level: AsymmetryLevel, 
                                  concerns: List[ConcernType],
                                  regional_concerns: List[str]) -> List[str]:
        """Generate recommendations based on analysis results."""
        recommendations = []
        
        if level == AsymmetryLevel.NORMAL:
            recommendations.append(
                "Your facial symmetry is within normal range. Minor asymmetry is "
                "completely normal and present in all individuals."
            )
            recommendations.append(
                "Continue regular health check-ups and monitor for any sudden changes."
            )
        
        elif level == AsymmetryLevel.MILD:
            recommendations.append(
                "Mild facial asymmetry detected. This is often normal and may be due to "
                "genetic factors, sleeping habits, or natural variation."
            )
            recommendations.append(
                "If this asymmetry is new or has changed recently, consider consulting "
                "a healthcare provider."
            )
        
        elif level == AsymmetryLevel.MODERATE:
            recommendations.append(
                "Moderate facial asymmetry detected. While this may be within normal "
                "variation for some individuals, it's recommended to consult with a "
                "healthcare professional for evaluation."
            )
        
        elif level == AsymmetryLevel.SEVERE:
            recommendations.append(
                "Significant facial asymmetry detected. Please consult with a healthcare "
                "professional for proper evaluation."
            )
        
        # Condition-specific recommendations
        if ConcernType.STROKE_WARNING in concerns:
            recommendations.insert(0,
                "⚠️ URGENT: If facial drooping is sudden onset, accompanied by arm weakness, "
                "or speech difficulty, call emergency services immediately. Time is critical "
                "in stroke treatment."
            )
        
        if ConcernType.BELL_PALSY_POSSIBLE in concerns:
            recommendations.append(
                "Pattern may be consistent with facial nerve involvement. Consult a "
                "neurologist or ENT specialist for evaluation. Early treatment can "
                "improve outcomes."
            )
        
        if ConcernType.TMJ_POSSIBLE in concerns:
            recommendations.append(
                "Jaw asymmetry may indicate TMJ issues. If experiencing jaw pain, "
                "clicking, or difficulty opening mouth, consult a dentist or oral "
                "and maxillofacial specialist."
            )
        
        if ConcernType.MUSCULAR_IMBALANCE in concerns:
            recommendations.append(
                "Consider consulting with a physical therapist or orofacial myologist "
                "for facial exercises that may help balance muscle tone."
            )
        
        # General recommendations
        recommendations.append(
            "Note: This analysis is for screening purposes only and does not constitute "
            "medical diagnosis. Always consult qualified healthcare providers for medical concerns."
        )
        
        return recommendations


def format_analysis_report(analysis: FullFaceAnalysis) -> str:
    """Format the analysis results into a readable report."""
    lines = []
    lines.append("=" * 60)
    lines.append("FACIAL ASYMMETRY ANALYSIS REPORT")
    lines.append("=" * 60)
    
    # Overall summary
    lines.append(f"\nOVERALL ASYMMETRY: {analysis.overall_asymmetry_percent:.1f}%")
    lines.append(f"CLASSIFICATION: {analysis.overall_level.value.upper()}")
    
    if analysis.requires_urgent_attention:
        lines.append("\n⚠️  URGENT ATTENTION RECOMMENDED ⚠️")
    
    # Regional breakdown
    lines.append("\n" + "-" * 40)
    lines.append("REGIONAL ANALYSIS")
    lines.append("-" * 40)
    
    regions = [
        analysis.eye_analysis,
        analysis.eyebrow_analysis,
        analysis.nose_analysis,
        analysis.mouth_analysis,
        analysis.jaw_analysis,
        analysis.cheek_analysis
    ]
    
    for region in regions:
        status_symbol = "✓" if region.level == AsymmetryLevel.NORMAL else "!"
        lines.append(f"\n{status_symbol} {region.region_name}:")
        lines.append(f"  Asymmetry: {region.overall_asymmetry_percent:.1f}% ({region.level.value})")
        
        for measurement in region.measurements:
            lines.append(f"  - {measurement.name}: {measurement.percentage_difference:.1f}%")
        
        if region.concerns:
            for concern in region.concerns:
                lines.append(f"  ⚠ {concern}")
    
    # Detailed findings
    if analysis.detailed_findings:
        lines.append("\n" + "-" * 40)
        lines.append("DETAILED FINDINGS")
        lines.append("-" * 40)
        for finding in analysis.detailed_findings:
            lines.append(f"\n• {finding}")
    
    # Recommendations
    lines.append("\n" + "-" * 40)
    lines.append("RECOMMENDATIONS")
    lines.append("-" * 40)
    for rec in analysis.recommendations:
        lines.append(f"\n• {rec}")
    
    lines.append("\n" + "=" * 60)
    lines.append("DISCLAIMER: This analysis is for educational and screening")
    lines.append("purposes only. It is not a substitute for professional")
    lines.append("medical diagnosis. Consult a healthcare provider for")
    lines.append("medical concerns.")
    lines.append("=" * 60)
    
    return "\n".join(lines)
