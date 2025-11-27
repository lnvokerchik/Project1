"""
AI-Powered Recommendation System for Facial Asymmetry Analysis

This module provides intelligent recommendations based on facial analysis results.
It can use either:
1. OpenAI GPT API for advanced natural language recommendations
2. A comprehensive rule-based expert system (fallback/default)

The recommendations are based on medical literature and clinical guidelines.
"""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json

from asymmetry_analyzer import (
    FullFaceAnalysis, 
    AsymmetryLevel, 
    ConcernType,
    RegionAnalysis
)

# Optional OpenAI import
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


@dataclass
class AIRecommendation:
    """Structured AI recommendation."""
    summary: str
    detailed_analysis: str
    risk_assessment: str
    action_items: List[str]
    lifestyle_recommendations: List[str]
    when_to_seek_help: List[str]
    follow_up_timeline: str
    confidence_level: str  # "high", "medium", "low"


class MedicalKnowledgeBase:
    """
    Expert knowledge base for facial asymmetry conditions.
    Based on peer-reviewed medical literature.
    """
    
    # Condition profiles based on clinical literature
    CONDITION_PROFILES = {
        ConcernType.BELL_PALSY_POSSIBLE: {
            "description": "Bell's palsy is a sudden weakness or paralysis of facial muscles, typically on one side",
            "typical_presentation": [
                "Sudden onset of unilateral facial weakness",
                "Inability to close eye on affected side",
                "Drooping of mouth corner",
                "Loss of forehead wrinkles on affected side",
                "Taste changes may occur"
            ],
            "risk_factors": [
                "Viral infections (especially herpes simplex)",
                "Diabetes",
                "Pregnancy (especially third trimester)",
                "Upper respiratory infections",
                "Compromised immune system"
            ],
            "urgency": "moderate",
            "specialists": ["Neurologist", "ENT Specialist", "Primary Care Physician"],
            "prognosis": "Most cases (85%) recover fully within 3-6 months with appropriate treatment",
            "reference": "Peitersen E. (2002). Acta Oto-laryngologica"
        },
        ConcernType.STROKE_WARNING: {
            "description": "Stroke occurs when blood supply to part of the brain is interrupted",
            "typical_presentation": [
                "Sudden facial drooping (usually one side)",
                "Arm or leg weakness",
                "Speech difficulties (slurred or confused)",
                "Sudden severe headache",
                "Vision problems"
            ],
            "fast_assessment": {
                "F": "Face drooping - Ask person to smile",
                "A": "Arm weakness - Ask to raise both arms",
                "S": "Speech difficulty - Ask to repeat a phrase",
                "T": "Time - Call emergency services immediately"
            },
            "urgency": "emergency",
            "specialists": ["Emergency Medicine", "Neurologist", "Stroke Unit"],
            "time_critical": "Treatment most effective within 3-4.5 hours of onset",
            "reference": "Goldstein LB, Simel DL. (2005). JAMA"
        },
        ConcernType.TMJ_POSSIBLE: {
            "description": "Temporomandibular joint disorders affect the jaw joint and surrounding muscles",
            "typical_presentation": [
                "Jaw pain or tenderness",
                "Clicking or popping sounds when opening mouth",
                "Difficulty or discomfort while chewing",
                "Jaw locking in open or closed position",
                "Facial pain, especially around jaw area"
            ],
            "risk_factors": [
                "Teeth grinding (bruxism)",
                "Jaw clenching",
                "Arthritis",
                "Jaw injury",
                "Stress and anxiety"
            ],
            "urgency": "low-moderate",
            "specialists": ["Dentist", "Oral and Maxillofacial Surgeon", "Physical Therapist"],
            "self_care": [
                "Soft food diet temporarily",
                "Avoid excessive jaw movements",
                "Apply warm/cold compresses",
                "Jaw relaxation exercises",
                "Stress management"
            ],
            "reference": "Haraguchi S, et al. (2008). The Angle Orthodontist"
        },
        ConcernType.MUSCULAR_IMBALANCE: {
            "description": "Facial muscle imbalance can result from habitual patterns or muscle tension differences",
            "common_causes": [
                "Habitual sleeping on one side",
                "Chewing preference (one-sided)",
                "Tension/stress patterns",
                "Previous dental work",
                "Postural habits"
            ],
            "urgency": "low",
            "specialists": ["Physical Therapist", "Orofacial Myologist", "Massage Therapist"],
            "exercises": [
                "Facial symmetry exercises",
                "Massage of tight facial muscles",
                "Mindful relaxation of facial tension",
                "Posture correction"
            ]
        }
    }
    
    # Lifestyle factors that influence facial symmetry
    LIFESTYLE_FACTORS = {
        "sleep_position": {
            "impact": "Consistently sleeping on one side can cause temporary asymmetry",
            "recommendation": "Try alternating sleep positions or using a contoured pillow"
        },
        "chewing_habits": {
            "impact": "Favoring one side while chewing can lead to muscle imbalance",
            "recommendation": "Consciously alternate chewing sides during meals"
        },
        "posture": {
            "impact": "Poor posture and forward head position can affect facial muscle tension",
            "recommendation": "Practice good posture, ergonomic workspace setup"
        },
        "stress": {
            "impact": "Stress can cause jaw clenching and facial tension",
            "recommendation": "Stress management techniques, consider night guard if grinding teeth"
        },
        "hydration": {
            "impact": "Dehydration can affect skin elasticity and facial appearance",
            "recommendation": "Maintain adequate hydration (8 glasses water daily)"
        }
    }


class RuleBasedAI:
    """
    Rule-based expert system for generating recommendations.
    Uses clinical decision rules based on medical literature.
    """
    
    def __init__(self):
        self.knowledge_base = MedicalKnowledgeBase()
    
    def generate_recommendation(self, analysis: FullFaceAnalysis) -> AIRecommendation:
        """Generate comprehensive recommendations based on analysis."""
        
        # Determine risk level
        risk_assessment = self._assess_risk(analysis)
        
        # Generate summary
        summary = self._generate_summary(analysis)
        
        # Generate detailed analysis
        detailed = self._generate_detailed_analysis(analysis)
        
        # Generate action items
        actions = self._generate_action_items(analysis)
        
        # Generate lifestyle recommendations
        lifestyle = self._generate_lifestyle_recommendations(analysis)
        
        # Generate warning signs
        warning_signs = self._generate_warning_signs(analysis)
        
        # Determine follow-up timeline
        timeline = self._determine_timeline(analysis)
        
        # Assess confidence
        confidence = self._assess_confidence(analysis)
        
        return AIRecommendation(
            summary=summary,
            detailed_analysis=detailed,
            risk_assessment=risk_assessment,
            action_items=actions,
            lifestyle_recommendations=lifestyle,
            when_to_seek_help=warning_signs,
            follow_up_timeline=timeline,
            confidence_level=confidence
        )
    
    def _assess_risk(self, analysis: FullFaceAnalysis) -> str:
        """Assess overall risk level."""
        if analysis.requires_urgent_attention:
            return ("HIGH RISK - Immediate medical evaluation recommended. "
                   "If symptoms are sudden onset, this may require emergency care.")
        
        if analysis.overall_level == AsymmetryLevel.SEVERE:
            return ("ELEVATED RISK - Significant asymmetry detected. "
                   "Professional medical evaluation recommended within 24-48 hours.")
        
        if analysis.overall_level == AsymmetryLevel.MODERATE:
            return ("MODERATE CONCERN - Notable asymmetry present. "
                   "Consider scheduling an appointment with a healthcare provider.")
        
        if analysis.overall_level == AsymmetryLevel.MILD:
            return ("LOW CONCERN - Mild asymmetry within expected variation. "
                   "Monitor for changes and consult if concerned.")
        
        return ("NORMAL - Facial symmetry within healthy range. "
               "No immediate concerns identified.")
    
    def _generate_summary(self, analysis: FullFaceAnalysis) -> str:
        """Generate a summary of findings."""
        level_descriptions = {
            AsymmetryLevel.NORMAL: "within normal limits",
            AsymmetryLevel.MILD: "showing mild variation",
            AsymmetryLevel.MODERATE: "showing moderate asymmetry",
            AsymmetryLevel.SEVERE: "showing significant asymmetry"
        }
        
        summary = f"Your facial symmetry analysis indicates overall asymmetry of " \
                  f"{analysis.overall_asymmetry_percent:.1f}%, which is " \
                  f"{level_descriptions[analysis.overall_level]}. "
        
        # Add concern-specific context
        if ConcernType.NONE in analysis.primary_concerns:
            summary += "No concerning patterns were identified."
        else:
            concern_count = len([c for c in analysis.primary_concerns if c != ConcernType.NONE])
            summary += f"{concern_count} area(s) of potential concern were identified " \
                      f"that may benefit from professional evaluation."
        
        return summary
    
    def _generate_detailed_analysis(self, analysis: FullFaceAnalysis) -> str:
        """Generate detailed analysis text."""
        sections = []
        
        # Regional analysis
        regions = [
            ("Eye Region", analysis.eye_analysis),
            ("Eyebrow Region", analysis.eyebrow_analysis),
            ("Nose Region", analysis.nose_analysis),
            ("Mouth Region", analysis.mouth_analysis),
            ("Jaw Region", analysis.jaw_analysis),
            ("Cheek Region", analysis.cheek_analysis)
        ]
        
        for name, region in regions:
            if region.level != AsymmetryLevel.NORMAL:
                sections.append(
                    f"• {name}: {region.overall_asymmetry_percent:.1f}% asymmetry "
                    f"({region.level.value})"
                )
        
        if not sections:
            return "All facial regions show symmetry within normal range."
        
        return "Regions with notable findings:\n" + "\n".join(sections)
    
    def _generate_action_items(self, analysis: FullFaceAnalysis) -> List[str]:
        """Generate prioritized action items."""
        actions = []
        
        if analysis.requires_urgent_attention:
            actions.append(
                "URGENT: If facial changes are sudden (within hours), use FAST assessment "
                "(Face-Arms-Speech-Time) and consider calling emergency services."
            )
        
        for concern in analysis.primary_concerns:
            if concern in self.knowledge_base.CONDITION_PROFILES:
                profile = self.knowledge_base.CONDITION_PROFILES[concern]
                specialists = profile.get("specialists", [])
                if specialists:
                    actions.append(
                        f"Consider consulting: {', '.join(specialists[:2])}"
                    )
        
        if analysis.overall_level in [AsymmetryLevel.MODERATE, AsymmetryLevel.SEVERE]:
            actions.append("Take photos in consistent lighting to track any changes over time")
            actions.append("Document when you first noticed any asymmetry")
        
        if analysis.overall_level == AsymmetryLevel.MILD:
            actions.append("Monitor for any changes in symmetry over the next few weeks")
        
        if not actions:
            actions.append("Continue regular health check-ups")
            actions.append("Perform self-assessment monthly to monitor for changes")
        
        return actions
    
    def _generate_lifestyle_recommendations(self, analysis: FullFaceAnalysis) -> List[str]:
        """Generate lifestyle recommendations."""
        recommendations = []
        
        # General recommendations for everyone
        if analysis.overall_level == AsymmetryLevel.NORMAL:
            recommendations.append("Maintain a balanced diet rich in vitamins and minerals")
            recommendations.append("Stay hydrated for optimal skin health")
            recommendations.append("Get adequate sleep (7-9 hours for adults)")
        
        # Concern-specific recommendations
        if ConcernType.TMJ_POSSIBLE in analysis.primary_concerns:
            profile = self.knowledge_base.CONDITION_PROFILES[ConcernType.TMJ_POSSIBLE]
            recommendations.extend(profile.get("self_care", [])[:3])
        
        if ConcernType.MUSCULAR_IMBALANCE in analysis.primary_concerns:
            profile = self.knowledge_base.CONDITION_PROFILES[ConcernType.MUSCULAR_IMBALANCE]
            recommendations.extend(profile.get("exercises", [])[:3])
        
        # Add lifestyle factor recommendations
        lifestyle = self.knowledge_base.LIFESTYLE_FACTORS
        if analysis.overall_level != AsymmetryLevel.NORMAL:
            recommendations.append(lifestyle["sleep_position"]["recommendation"])
            recommendations.append(lifestyle["chewing_habits"]["recommendation"])
            recommendations.append(lifestyle["stress"]["recommendation"])
        
        return recommendations[:6]  # Limit to 6 recommendations
    
    def _generate_warning_signs(self, analysis: FullFaceAnalysis) -> List[str]:
        """Generate warning signs that require immediate attention."""
        warnings = [
            "Sudden onset of facial weakness or drooping",
            "Facial changes accompanied by arm weakness or numbness",
            "Difficulty speaking or slurred speech",
            "Sudden severe headache with facial changes",
            "Inability to close one eye completely",
            "Rapidly progressive facial weakness over hours",
            "Facial numbness or tingling that is new"
        ]
        
        if analysis.requires_urgent_attention:
            warnings.insert(0, 
                "⚠️ Your current analysis shows patterns that warrant prompt evaluation"
            )
        
        return warnings
    
    def _determine_timeline(self, analysis: FullFaceAnalysis) -> str:
        """Determine appropriate follow-up timeline."""
        if analysis.requires_urgent_attention:
            return "Immediate evaluation recommended if symptoms are sudden onset"
        
        if analysis.overall_level == AsymmetryLevel.SEVERE:
            return "Seek professional evaluation within 24-48 hours"
        
        if analysis.overall_level == AsymmetryLevel.MODERATE:
            return "Consider scheduling an appointment within 1-2 weeks"
        
        if analysis.overall_level == AsymmetryLevel.MILD:
            return "Monitor and re-assess in 2-4 weeks; consult if worsening"
        
        return "Routine monitoring; re-assess monthly or if changes occur"
    
    def _assess_confidence(self, analysis: FullFaceAnalysis) -> str:
        """Assess confidence level of the analysis."""
        # Based on measurement consistency and clear patterns
        asymmetries = [
            analysis.eye_analysis.overall_asymmetry_percent,
            analysis.eyebrow_analysis.overall_asymmetry_percent,
            analysis.mouth_analysis.overall_asymmetry_percent,
            analysis.jaw_analysis.overall_asymmetry_percent
        ]
        
        variance = max(asymmetries) - min(asymmetries)
        
        if variance < 3:
            return "high"
        elif variance < 7:
            return "medium"
        else:
            return "medium"  # High variance might indicate measurement variability


class OpenAIRecommendationEngine:
    """
    Uses OpenAI GPT for advanced natural language recommendations.
    Requires OPENAI_API_KEY environment variable.
    """
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        self.client = OpenAI(api_key=api_key)
        self.knowledge_base = MedicalKnowledgeBase()
    
    def generate_recommendation(self, analysis: FullFaceAnalysis) -> AIRecommendation:
        """Generate recommendations using OpenAI GPT."""
        
        # Prepare analysis data for the prompt
        analysis_data = self._prepare_analysis_data(analysis)
        
        # Create the prompt
        prompt = self._create_prompt(analysis_data)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for more consistent medical advice
                max_tokens=1500
            )
            
            # Parse the response
            return self._parse_response(response.choices[0].message.content, analysis)
            
        except Exception as e:
            # Fallback to rule-based system
            print(f"OpenAI API error: {e}. Falling back to rule-based system.")
            fallback = RuleBasedAI()
            return fallback.generate_recommendation(analysis)
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for medical context."""
        return """You are a medical AI assistant specialized in facial analysis and 
neurology. You help interpret facial asymmetry measurements and provide educational 
guidance. 

IMPORTANT GUIDELINES:
1. Always emphasize that this is screening information, not diagnosis
2. Recommend professional medical consultation for any concerns
3. Use FAST stroke assessment language when appropriate
4. Be accurate but accessible in your explanations
5. Prioritize safety - when in doubt, recommend professional evaluation
6. Reference scientific literature when relevant
7. Provide actionable, practical recommendations

Your responses should be structured, clear, and medically accurate while being 
understandable to the general public."""
    
    def _prepare_analysis_data(self, analysis: FullFaceAnalysis) -> Dict[str, Any]:
        """Prepare analysis data for the prompt."""
        return {
            "overall_asymmetry": analysis.overall_asymmetry_percent,
            "overall_level": analysis.overall_level.value,
            "eye_asymmetry": analysis.eye_analysis.overall_asymmetry_percent,
            "eyebrow_asymmetry": analysis.eyebrow_analysis.overall_asymmetry_percent,
            "mouth_asymmetry": analysis.mouth_analysis.overall_asymmetry_percent,
            "jaw_asymmetry": analysis.jaw_analysis.overall_asymmetry_percent,
            "nose_asymmetry": analysis.nose_analysis.overall_asymmetry_percent,
            "cheek_asymmetry": analysis.cheek_analysis.overall_asymmetry_percent,
            "concerns": [c.value for c in analysis.primary_concerns],
            "requires_urgent": analysis.requires_urgent_attention,
            "detailed_findings": analysis.detailed_findings
        }
    
    def _create_prompt(self, data: Dict[str, Any]) -> str:
        """Create the analysis prompt."""
        return f"""Analyze the following facial asymmetry measurements and provide recommendations:

MEASUREMENTS:
- Overall asymmetry: {data['overall_asymmetry']:.1f}% ({data['overall_level']})
- Eye region: {data['eye_asymmetry']:.1f}%
- Eyebrow region: {data['eyebrow_asymmetry']:.1f}%
- Mouth region: {data['mouth_asymmetry']:.1f}%
- Jaw region: {data['jaw_asymmetry']:.1f}%
- Nose region: {data['nose_asymmetry']:.1f}%
- Cheek region: {data['cheek_asymmetry']:.1f}%

DETECTED CONCERNS: {', '.join(data['concerns'])}
REQUIRES URGENT ATTENTION: {data['requires_urgent']}

DETAILED FINDINGS:
{chr(10).join(data['detailed_findings'])}

Please provide:
1. A brief summary of the findings
2. Risk assessment
3. 3-5 specific action items
4. 3-5 lifestyle recommendations
5. Warning signs that require immediate medical attention
6. Recommended follow-up timeline

Format your response in clear sections with headers."""
    
    def _parse_response(self, response_text: str, 
                        analysis: FullFaceAnalysis) -> AIRecommendation:
        """Parse the GPT response into structured format."""
        # Simple parsing - in production, would use more robust parsing
        sections = response_text.split("\n\n")
        
        # Default values
        summary = sections[0] if sections else "Analysis complete."
        detailed = response_text
        
        # Extract action items and recommendations from response
        action_items = []
        lifestyle_recs = []
        warnings = []
        
        for section in sections:
            lower_section = section.lower()
            if "action" in lower_section or "step" in lower_section:
                items = [line.strip("- •1234567890.") for line in section.split("\n") 
                        if line.strip() and not line.startswith("#")]
                action_items.extend([i for i in items if len(i) > 10])
            elif "lifestyle" in lower_section or "recommendation" in lower_section:
                items = [line.strip("- •1234567890.") for line in section.split("\n") 
                        if line.strip() and not line.startswith("#")]
                lifestyle_recs.extend([i for i in items if len(i) > 10])
            elif "warning" in lower_section or "urgent" in lower_section:
                items = [line.strip("- •1234567890.") for line in section.split("\n") 
                        if line.strip() and not line.startswith("#")]
                warnings.extend([i for i in items if len(i) > 10])
        
        # Ensure we have content
        if not action_items:
            action_items = ["Consult a healthcare provider for professional evaluation"]
        if not lifestyle_recs:
            lifestyle_recs = ["Maintain regular health monitoring"]
        if not warnings:
            warnings = ["Sudden facial weakness", "Difficulty speaking", 
                       "Arm weakness accompanying facial changes"]
        
        # Determine risk assessment
        if analysis.requires_urgent_attention:
            risk = "HIGH - Immediate evaluation recommended"
        elif analysis.overall_level == AsymmetryLevel.SEVERE:
            risk = "ELEVATED - Professional evaluation recommended"
        elif analysis.overall_level == AsymmetryLevel.MODERATE:
            risk = "MODERATE - Consider consultation"
        else:
            risk = "LOW - Within normal variation"
        
        return AIRecommendation(
            summary=summary[:500],  # Limit length
            detailed_analysis=detailed,
            risk_assessment=risk,
            action_items=action_items[:5],
            lifestyle_recommendations=lifestyle_recs[:5],
            when_to_seek_help=warnings[:5],
            follow_up_timeline=self._get_timeline(analysis),
            confidence_level="high" if analysis.overall_level != AsymmetryLevel.SEVERE else "medium"
        )
    
    def _get_timeline(self, analysis: FullFaceAnalysis) -> str:
        """Get follow-up timeline."""
        if analysis.requires_urgent_attention:
            return "Immediate if sudden onset"
        if analysis.overall_level == AsymmetryLevel.SEVERE:
            return "Within 24-48 hours"
        if analysis.overall_level == AsymmetryLevel.MODERATE:
            return "Within 1-2 weeks"
        return "Routine monitoring monthly"


class AIRecommendationEngine:
    """
    Main AI recommendation engine that selects the appropriate backend.
    """
    
    def __init__(self, use_openai: bool = False):
        """
        Initialize the AI recommendation engine.
        
        Args:
            use_openai: If True and API key available, use OpenAI GPT
        """
        self.use_openai = use_openai and OPENAI_AVAILABLE
        
        if self.use_openai:
            try:
                self.engine = OpenAIRecommendationEngine()
                print("Using OpenAI GPT for recommendations")
            except ValueError:
                print("OpenAI API key not found. Using rule-based system.")
                self.engine = RuleBasedAI()
                self.use_openai = False
        else:
            self.engine = RuleBasedAI()
            print("Using rule-based expert system for recommendations")
    
    def generate_recommendation(self, analysis: FullFaceAnalysis) -> AIRecommendation:
        """Generate AI-powered recommendations."""
        return self.engine.generate_recommendation(analysis)
    
    def format_recommendation(self, rec: AIRecommendation) -> str:
        """Format recommendation for display."""
        lines = []
        
        lines.append("=" * 60)
        lines.append("AI-POWERED HEALTH RECOMMENDATIONS")
        lines.append("=" * 60)
        
        lines.append(f"\n📊 SUMMARY")
        lines.append("-" * 40)
        lines.append(rec.summary)
        
        lines.append(f"\n⚠️ RISK ASSESSMENT: {rec.risk_assessment}")
        
        lines.append(f"\n📋 ACTION ITEMS")
        lines.append("-" * 40)
        for i, action in enumerate(rec.action_items, 1):
            lines.append(f"{i}. {action}")
        
        lines.append(f"\n🏃 LIFESTYLE RECOMMENDATIONS")
        lines.append("-" * 40)
        for rec_item in rec.lifestyle_recommendations:
            lines.append(f"• {rec_item}")
        
        lines.append(f"\n🚨 SEEK IMMEDIATE HELP IF:")
        lines.append("-" * 40)
        for warning in rec.when_to_seek_help:
            lines.append(f"• {warning}")
        
        lines.append(f"\n📅 FOLLOW-UP: {rec.follow_up_timeline}")
        lines.append(f"🎯 Confidence Level: {rec.confidence_level}")
        
        lines.append("\n" + "=" * 60)
        lines.append("This analysis is for educational purposes only.")
        lines.append("Consult healthcare professionals for medical advice.")
        lines.append("=" * 60)
        
        return "\n".join(lines)
