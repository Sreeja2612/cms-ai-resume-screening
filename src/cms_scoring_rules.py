"""
CMS Scoring Rules Engine - Implements CMS-specific evaluation logic
Rules-based scoring with CTAP/ICTAP/Veterans priority and competency weighting
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class WellQualifiedStatus(Enum):
    """Well-qualified determination"""
    WELL_QUALIFIED = "Well-Qualified"
    ADEQUATELY_QUALIFIED = "Adequately-Qualified"
    NOT_QUALIFIED = "Not Qualified"


@dataclass
class CMSScoringRules:
    """CMS-specific scoring rules and weights"""
    
    # Qualification score thresholds
    WELL_QUALIFIED_SCORE = 85  # 85+ = Well-Qualified
    ADEQUATELY_QUALIFIED_SCORE = 70  # 70-84 = Adequately-Qualified
    NOT_QUALIFIED_SCORE = 0  # <70 = Not Qualified
    
    # Competency weights (must sum to 1.0)
    COMPETENCY_WEIGHTS = {
        "Attention to Detail": 0.20,
        "Customer Service": 0.15,
        "Oral Communication": 0.15,
        "Problem Solving": 0.20,
        "Federal Hiring Knowledge": 0.30
    }
    
    # Priority point assignments
    PRIORITY_POINTS = {
        "CTAP": 50,  # CTAP well-qualified gets 50 points bonus
        "ICTAP": 40,  # ICTAP well-qualified gets 40 points bonus
        "VETERANS_10_POINT": 10,  # 10-point veterans' preference
        "VETERANS_5_POINT": 5,   # 5-point veterans' preference
        "GENERAL": 0  # No priority
    }
    
    # Specialized experience weight
    SPECIALIZED_EXPERIENCE_WEIGHT = 0.25
    
    # Time-in-grade bonus
    TIME_IN_GRADE_BONUS = 5  # +5 points for meeting time-in-grade


class CMSScoringEngine:
    """Implements CMS rules-based scoring logic"""
    
    def __init__(self, rules: CMSScoringRules = None):
        self.rules = rules or CMSScoringRules()
    
    def calculate_competency_score(self, competency_ratings: List[Dict]) -> float:
        """
        Calculate weighted competency score (0-100)
        
        Args:
            competency_ratings: List of {"competency": name, "rating": 1-5, ...}
        
        Returns:
            Weighted score 0-100
        """
        if not competency_ratings:
            return 0.0
        
        total_score = 0.0
        
        for rating_data in competency_ratings:
            competency_name = rating_data.get("competency", "")
            rating = int(rating_data.get("rating", 1))  # 1-5 scale
            
            # Get weight for this competency
            weight = self.rules.COMPETENCY_WEIGHTS.get(competency_name, 0.10)
            
            # Convert rating (1-5) to score (20-100)
            score = (rating / 5.0) * 100
            
            total_score += score * weight
        
        return total_score
    
    def determine_well_qualified(self, qualification_score: float) -> WellQualifiedStatus:
        """
        Determine well-qualified status based on score
        
        Args:
            qualification_score: Score 0-100
        
        Returns:
            WellQualifiedStatus enum
        """
        if qualification_score >= self.rules.WELL_QUALIFIED_SCORE:
            return WellQualifiedStatus.WELL_QUALIFIED
        elif qualification_score >= self.rules.ADEQUATELY_QUALIFIED_SCORE:
            return WellQualifiedStatus.ADEQUATELY_QUALIFIED
        else:
            return WellQualifiedStatus.NOT_QUALIFIED
    
    def calculate_priority_score(self, priority_group: str, 
                                qualification_score: float,
                                time_in_grade_met: bool = False) -> int:
        """
        Calculate total priority score combining qualification and priority points
        
        Args:
            priority_group: Priority group (CTAP, ICTAP, VETERANS_10_POINT, etc)
            qualification_score: Qualification score 0-100
            time_in_grade_met: Whether time-in-grade requirement is met
        
        Returns:
            Total priority score
        """
        base_score = int(qualification_score)
        priority_bonus = self.rules.PRIORITY_POINTS.get(priority_group, 0)
        time_in_grade_bonus = self.rules.TIME_IN_GRADE_BONUS if time_in_grade_met else 0
        
        total = base_score + priority_bonus + time_in_grade_bonus
        
        return total
    
    def apply_ctap_logic(self, is_ctap_eligible: bool, 
                        is_well_qualified: bool) -> Dict:
        """
        Apply CTAP priority logic
        
        Args:
            is_ctap_eligible: From SF-50 (surplus/displaced)
            is_well_qualified: Based on qualification score >= 85
        
        Returns:
            Dict with priority determination and explanation
        """
        result = {
            "applies": False,
            "priority_group": None,
            "explanation": ""
        }
        
        if not is_ctap_eligible:
            result["explanation"] = "Employee does not have surplus/displaced status"
            return result
        
        if not is_well_qualified:
            result["explanation"] = "Employee must be well-qualified (score 85+) for CTAP consideration"
            return result
        
        result["applies"] = True
        result["priority_group"] = "CTAP"
        result["explanation"] = "Eligible for CTAP priority (surplus/displaced + well-qualified)"
        
        return result
    
    def apply_ictap_logic(self, is_ictap_eligible: bool,
                         is_well_qualified: bool) -> Dict:
        """
        Apply ICTAP priority logic
        
        Args:
            is_ictap_eligible: Based on separation within ICTAP window
            is_well_qualified: Based on qualification score >= 85
        
        Returns:
            Dict with priority determination and explanation
        """
        result = {
            "applies": False,
            "priority_group": None,
            "explanation": ""
        }
        
        if not is_ictap_eligible:
            result["explanation"] = "Employee does not qualify for ICTAP window"
            return result
        
        if not is_well_qualified:
            result["explanation"] = "Employee must be well-qualified (score 85+) for ICTAP consideration"
            return result
        
        result["applies"] = True
        result["priority_group"] = "ICTAP"
        result["explanation"] = "Eligible for ICTAP priority (separated within window + well-qualified)"
        
        return result
    
    def apply_veterans_preference_logic(self, is_veteran: bool,
                                       character_of_service: str,
                                       disability_rating: int = 0) -> Dict:
        """
        Apply Veterans' Preference logic
        
        Args:
            is_veteran: Whether person served in military
            character_of_service: "Honorable", "General", etc (from DD-214)
            disability_rating: VA disability rating 0-100
        
        Returns:
            Dict with preference determination
        """
        result = {
            "applies": False,
            "preference_type": "none",
            "preference_points": 0,
            "explanation": ""
        }
        
        if not is_veteran:
            result["explanation"] = "No military service record"
            return result
        
        if character_of_service.lower() != "honorable":
            result["explanation"] = f"Character of service is '{character_of_service}', not Honorable"
            return result
        
        # Honorable discharge confirmed
        result["applies"] = True
        
        if disability_rating > 0:
            result["preference_type"] = "10-point"
            result["preference_points"] = 10
            result["explanation"] = f"Disabled Veteran (10-point preference, {disability_rating}% disability rating)"
        else:
            result["preference_type"] = "5-point"
            result["preference_points"] = 5
            result["explanation"] = "Honorably Discharged Veteran (5-point preference)"
        
        return result
    
    def rank_candidates(self, assessments: List[Dict], priorities: List[Dict]) -> List[Dict]:
        """
        Rank candidates using CMS logic:
        1. CTAP (if well-qualified)
        2. ICTAP (if well-qualified)
        3. Veterans' Preference (10-point, then 5-point)
        4. General public (by qualification score)
        
        Args:
            assessments: List of qualification assessments
            priorities: List of priority evaluations
        
        Returns:
            Ranked list of candidates with ranking info
        """
        priority_map = {p["applicant_id"]: p for p in priorities}
        
        # Add priority group and ranking score to assessments
        ranked_data = []
        
        for assessment in assessments:
            app_id = assessment["applicant_id"]
            priority = priority_map.get(app_id, {})
            
            # Determine priority order
            priority_group = priority.get("priority_group", "GENERAL")
            qualification_score = assessment.get("overall_score", 0)
            
            # Ranking score calculation
            ranking_score = self._calculate_ranking_score(
                priority_group=priority_group,
                qualification_score=qualification_score,
                preference_points=priority.get("total_preference_points", 0)
            )
            
            ranked_data.append({
                "applicant_id": app_id,
                "qualification_score": qualification_score,
                "priority_group": priority_group,
                "preference_points": priority.get("total_preference_points", 0),
                "ranking_score": ranking_score,
                "assessment": assessment,
                "priority": priority
            })
        
        # Sort by ranking score (highest first), then by qualification score
        ranked_data.sort(
            key=lambda x: (
                -self._priority_order(x["priority_group"]),
                -x["ranking_score"],
                -x["qualification_score"]
            )
        )
        
        return ranked_data
    
    def _calculate_ranking_score(self, priority_group: str,
                                qualification_score: float,
                                preference_points: int) -> float:
        """
        Calculate overall ranking score for sorting
        
        Priority order:
        1. CTAP (with bonus)
        2. ICTAP (with bonus)
        3. Veterans (with preference points)
        4. General (by score)
        """
        base_score = qualification_score
        
        priority_bonus_map = {
            "CTAP": 50,
            "ICTAP": 40,
            "VETERANS_10_POINT": 10 + preference_points,
            "VETERANS_5_POINT": 5 + preference_points,
            "GENERAL": 0
        }
        
        bonus = priority_bonus_map.get(priority_group, 0)
        
        return base_score + bonus
    
    def _priority_order(self, priority_group: str) -> int:
        """
        Return priority order index (lower = higher priority)
        Used for sorting
        """
        priority_order = {
            "CTAP": 0,
            "ICTAP": 1,
            "VETERANS_10_POINT": 2,
            "VETERANS_5_POINT": 3,
            "GENERAL": 4
        }
        
        return priority_order.get(priority_group, 99)
    
    def generate_scoring_explanation(self, assessment: Dict, priority: Dict) -> str:
        """
        Generate human-readable explanation of scoring decision
        
        Args:
            assessment: Qualification assessment
            priority: Priority evaluation
        
        Returns:
            Explanation text
        """
        explanation = []
        
        # Qualification score
        score = assessment.get("overall_score", 0)
        status = self.determine_well_qualified(score)
        explanation.append(f"**Qualification Score**: {score:.1f}/100 ({status.value})")
        
        # Competencies
        competency_ratings = assessment.get("competency_ratings", [])
        if competency_ratings:
            explanation.append(f"**Competencies Assessed**: {len(competency_ratings)}")
            for comp in competency_ratings[:2]:
                explanation.append(f"  - {comp.get('competency', 'Unknown')}: {comp.get('rating', 0)}/5")
        
        # Priority group
        priority_group = priority.get("priority_group", "GENERAL")
        explanation.append(f"\n**Hiring Priority**: {priority_group}")
        
        # Veterans' Preference
        if priority_group.startswith("VETERANS"):
            vets_pref = priority.get("veterans_preference", {})
            explanation.append(f"  - Preference Type: {vets_pref.get('preference_type', 'none')}")
            explanation.append(f"  - Character of Service: {vets_pref.get('character_of_service', 'N/A')}")
        
        # CTAP/ICTAP
        if priority_group in ["CTAP", "ICTAP"]:
            explanation.append(f"  - Well-Qualified Status Met: Yes (score {score:.1f} ≥ 85)")
        
        return "\n".join(explanation)


def create_scoring_engine(rules: CMSScoringRules = None) -> CMSScoringEngine:
    """Factory function to create scoring engine"""
    return CMSScoringEngine(rules=rules)
