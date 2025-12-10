"""
Hiring Priority Module - Handles Veterans' Preference, CTAP, ICTAP verification and prioritization
"""
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class PriorityGroup(Enum):
    """Hiring priority groups in federal employment"""
    CTAP = "CTAP"  # Career Transition Assistance Plan (internal)
    ICTAP = "ICTAP"  # Interagency Career Transition Assistance Plan
    VETERANS_10_POINT = "VETERANS_10_POINT"  # 10-point Veterans' Preference (disabled)
    VETERANS_5_POINT = "VETERANS_5_POINT"  # 5-point Veterans' Preference (standard)
    ELIGIBLE_RELATIVE = "ELIGIBLE_RELATIVE"  # Eligible relative of disabled veteran
    GENERAL = "GENERAL"  # No special priority


@dataclass
class VeteransPreference:
    """Veterans' Preference determination"""
    is_veteran: bool = False
    preference_type: str = "none"  # "5-point", "10-point", "none"
    disability_rating: int = 0  # 0-100
    is_disabled_veteran: bool = False
    character_of_service: str = ""  # "Honorable", "General", "Other"
    is_honorable_discharge: bool = False
    eligible_relative: bool = False
    preference_points: int = 0
    flags: List[str] = field(default_factory=list)


@dataclass
class CTAPEligibility:
    """CTAP eligibility determination"""
    is_eligible: bool = False
    is_well_qualified: bool = False
    surplus_status: bool = False
    displaced_status: bool = False
    time_in_grade_met: bool = False
    agency: str = ""
    notes: List[str] = field(default_factory=list)


@dataclass
class ICTAPEligibility:
    """ICTAP eligibility determination"""
    is_eligible: bool = False
    is_well_qualified: bool = False
    separation_date: Optional[str] = None
    time_since_separation_days: int = 0
    notes: List[str] = field(default_factory=list)


@dataclass
class HiringPriority:
    """Complete hiring priority assessment"""
    applicant_id: str
    priority_group: PriorityGroup = PriorityGroup.GENERAL
    total_preference_points: int = 0
    veterans_preference: VeteransPreference = field(default_factory=VeteransPreference)
    ctap_eligibility: CTAPEligibility = field(default_factory=CTAPEligibility)
    ictap_eligibility: ICTAPEligibility = field(default_factory=ICTAPEligibility)
    verification_status: str = "pending"  # pending, verified, unverifiable
    verification_flags: List[str] = field(default_factory=list)
    notes: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "applicant_id": self.applicant_id,
            "priority_group": self.priority_group.value,
            "total_preference_points": self.total_preference_points,
            "veterans_preference": {
                "is_veteran": self.veterans_preference.is_veteran,
                "preference_type": self.veterans_preference.preference_type,
                "disability_rating": self.veterans_preference.disability_rating,
                "character_of_service": self.veterans_preference.character_of_service,
                "preference_points": self.veterans_preference.preference_points,
                "flags": self.veterans_preference.flags
            },
            "ctap_eligible": self.ctap_eligibility.is_eligible,
            "ctap_well_qualified": self.ctap_eligibility.is_well_qualified,
            "ictap_eligible": self.ictap_eligibility.is_eligible,
            "verification_status": self.verification_status,
            "verification_flags": self.verification_flags,
            "notes": self.notes
        }


class HiringPriorityEvaluator:
    """Evaluates applicants for hiring priorities"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
    
    def evaluate_priority(self, applicant_profile: 'ApplicantProfile',
                         qualification_score: float = 0) -> HiringPriority:
        """
        Evaluate applicant's hiring priority group.
        Requires DD-214 (military), SF-50 (federal employment), and optional SF-15.
        """
        priority = HiringPriority(applicant_id=applicant_profile.applicant_id)
        
        # Extract data
        dd214_data = applicant_profile.dd214_data or {}
        sf50_data = applicant_profile.sf50_data or {}
        
        # Evaluate Veterans' Preference first (highest priority)
        priority.veterans_preference = self._evaluate_veterans_preference(dd214_data)
        
        # Evaluate CTAP (internal priority)
        priority.ctap_eligibility = self._evaluate_ctap(sf50_data, qualification_score)
        
        # Evaluate ICTAP (interagency priority)
        priority.ictap_eligibility = self._evaluate_ictap(sf50_data, qualification_score)
        
        # Determine overall priority group
        priority.priority_group = self._determine_priority_group(
            priority.veterans_preference,
            priority.ctap_eligibility,
            priority.ictap_eligibility
        )
        
        # Calculate total preference points
        priority.total_preference_points = priority.veterans_preference.preference_points
        
        return priority
    
    def _evaluate_veterans_preference(self, dd214_data: Dict) -> VeteransPreference:
        """Evaluate Veterans' Preference based on DD-214"""
        pref = VeteransPreference()
        
        if not dd214_data:
            pref.flags.append("DD-214 not provided")
            return pref
        
        # Check character of service
        character = dd214_data.get("character_of_service", "").lower()
        pref.character_of_service = character
        pref.is_honorable_discharge = character == "honorable"
        
        if not pref.is_honorable_discharge:
            pref.flags.append(f"Character of service is '{character}', not 'Honorable'")
            return pref
        
        # Verified as veteran with honorable discharge
        pref.is_veteran = True
        
        # Check for disability rating (10-point preference)
        disability_rating = dd214_data.get("disability_rating", 0)
        if isinstance(disability_rating, str):
            try:
                disability_rating = int(disability_rating.replace("%", ""))
            except:
                disability_rating = 0
        
        pref.disability_rating = disability_rating
        pref.is_disabled_veteran = disability_rating > 0
        
        if pref.is_disabled_veteran:
            pref.preference_type = "10-point"
            pref.preference_points = 10
        else:
            pref.preference_type = "5-point"
            pref.preference_points = 5
        
        return pref
    
    def _evaluate_ctap(self, sf50_data: Dict, qualification_score: float) -> CTAPEligibility:
        """Evaluate CTAP eligibility based on SF-50"""
        ctap = CTAPEligibility()
        
        if not sf50_data:
            ctap.notes.append("SF-50 not provided")
            return ctap
        
        # Check surplus/displaced status
        employment_status = sf50_data.get("employment_status", "").lower()
        ctap.surplus_status = "surplus" in employment_status
        ctap.displaced_status = "displaced" in employment_status
        
        if not (ctap.surplus_status or ctap.displaced_status):
            ctap.notes.append("Employee is not surplus or displaced")
            return ctap
        
        ctap.is_eligible = True
        ctap.agency = sf50_data.get("agency", "Unknown")
        
        # Check time-in-grade requirement (must have 52 weeks at current grade)
        time_in_grade = sf50_data.get("time_in_grade_years", 0)
        ctap.time_in_grade_met = time_in_grade >= 1  # Conservative: 1 year minimum
        
        # Check if well-qualified (score >= 80)
        ctap.is_well_qualified = qualification_score >= 80
        
        if ctap.is_well_qualified:
            ctap.notes.append(f"Well-qualified status verified (score: {qualification_score:.0f})")
        else:
            ctap.notes.append(f"Not well-qualified; score is {qualification_score:.0f} (80+ required)")
        
        return ctap
    
    def _evaluate_ictap(self, sf50_data: Dict, qualification_score: float) -> ICTAPEligibility:
        """Evaluate ICTAP eligibility based on SF-50"""
        ictap = ICTAPEligibility()
        
        if not sf50_data:
            ictap.notes.append("SF-50 not provided")
            return ictap
        
        # Check if separated within ICTAP period (typically 2 years)
        employment_status = sf50_data.get("employment_status", "").lower()
        if "separated" not in employment_status and "transition" not in employment_status:
            ictap.notes.append("Employee has not separated or transitioned")
            return ictap
        
        ictap.is_eligible = True
        
        # Check if well-qualified
        ictap.is_well_qualified = qualification_score >= 80
        
        if ictap.is_well_qualified:
            ictap.notes.append(f"Well-qualified status verified (score: {qualification_score:.0f})")
        else:
            ictap.notes.append(f"Not well-qualified; score is {qualification_score:.0f}")
        
        return ictap
    
    def _determine_priority_group(self, vets_pref: VeteransPreference,
                                  ctap: CTAPEligibility,
                                  ictap: ICTAPEligibility) -> PriorityGroup:
        """Determine applicant's priority group based on eligibilities"""
        # CTAP has highest priority if well-qualified
        if ctap.is_eligible and ctap.is_well_qualified:
            return PriorityGroup.CTAP
        
        # ICTAP next
        if ictap.is_eligible and ictap.is_well_qualified:
            return PriorityGroup.ICTAP
        
        # Veterans' Preference groups
        if vets_pref.is_veteran:
            if vets_pref.is_disabled_veteran:
                return PriorityGroup.VETERANS_10_POINT
            else:
                return PriorityGroup.VETERANS_5_POINT
        
        # General public
        return PriorityGroup.GENERAL
    
    def rank_by_priority(self, priorities: List[HiringPriority]) -> List[HiringPriority]:
        """Rank applicants by priority group and preference points"""
        priority_order = {
            PriorityGroup.CTAP: 0,
            PriorityGroup.ICTAP: 1,
            PriorityGroup.VETERANS_10_POINT: 2,
            PriorityGroup.VETERANS_5_POINT: 3,
            PriorityGroup.ELIGIBLE_RELATIVE: 4,
            PriorityGroup.GENERAL: 5
        }
        
        # Sort by priority group, then by preference points (descending), then by applicant ID
        sorted_priorities = sorted(
            priorities,
            key=lambda x: (
                priority_order.get(x.priority_group, 99),
                -x.total_preference_points,
                x.applicant_id
            )
        )
        
        return sorted_priorities
    
    def generate_priority_report(self, priorities: List[HiringPriority]) -> Dict:
        """Generate summary report of priority groups"""
        report = {
            "total_applicants": len(priorities),
            "by_group": {},
            "ranking": []
        }
        
        # Count by group
        for group in PriorityGroup:
            count = len([p for p in priorities if p.priority_group == group])
            report["by_group"][group.value] = count
        
        # Ranked list
        ranked = self.rank_by_priority(priorities)
        for i, priority in enumerate(ranked):
            report["ranking"].append({
                "rank": i + 1,
                "applicant_id": priority.applicant_id,
                "priority_group": priority.priority_group.value,
                "preference_points": priority.total_preference_points
            })
        
        return report


def create_hiring_priority_evaluator(llm_client=None) -> HiringPriorityEvaluator:
    """Factory function to create hiring priority evaluator"""
    return HiringPriorityEvaluator(llm_client=llm_client)
