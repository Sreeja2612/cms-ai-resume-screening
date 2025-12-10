"""
Falsification Detection Module - Scans for resume anomalies and inconsistencies
"""
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import re
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Falsification risk levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class FalsificationRisk:
    """Falsification risk assessment"""
    applicant_id: str = ""  # Added for tracking
    risk_level: RiskLevel = RiskLevel.LOW
    similarity_to_joa: float = 0.0  # 0-100 percentage
    verbatim_joa_copying: bool = False
    date_inconsistencies: List[str] = field(default_factory=list)
    suspicious_patterns: List[str] = field(default_factory=list)
    red_flags: List[str] = field(default_factory=list)
    template_match_score: float = 0.0  # 0-100 percentage
    recommendation: str = ""
    verification_required: bool = False
    flagged_sections: List[Dict] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "risk_level": self.risk_level.value,
            "similarity_to_joa": self.similarity_to_joa,
            "verbatim_joa_copying": self.verbatim_joa_copying,
            "date_inconsistencies": self.date_inconsistencies,
            "suspicious_patterns": self.suspicious_patterns,
            "red_flags": self.red_flags,
            "template_match_score": self.template_match_score,
            "recommendation": self.recommendation,
            "verification_required": self.verification_required
        }


class FalsificationDetector:
    """Detects potential resume falsifications and inconsistencies"""
    
    # Common resume templates keywords (for template detection)
    TEMPLATE_INDICATORS = [
        "responsible for", "managed", "coordinated", "facilitated",
        "collaborated with", "developed and implemented", "demonstrated strong",
        "key accomplishment", "spearheaded", "championed", "leveraged",
        "synergized", "optimized", "streamlined", "exceeded targets"
    ]
    
    # Suspicious patterns
    SUSPICIOUS_KEYWORDS = [
        "expert", "genius", "revolutionary", "groundbreaking",
        "unprecedented", "state-of-the-art", "world-class"
    ]
    
    def __init__(self, llm_client=None, similarity_threshold: int = 90):
        self.llm_client = llm_client
        self.similarity_threshold = similarity_threshold
    
    def assess_falsification_risk(self, resume_text: str, position_text: str,
                                  resume_data: Dict = None,
                                  supporting_docs: Dict = None) -> FalsificationRisk:
        """
        Assess falsification risk for a resume.
        Checks for JOA verbatim copying, template usage, date inconsistencies, etc.
        """
        risk = FalsificationRisk()
        
        # Use LLM if available
        if self.llm_client:
            risk = self._assess_with_llm(resume_text, position_text, supporting_docs, risk)
        
        # Run rule-based checks regardless
        risk = self._run_rule_based_checks(resume_text, position_text, resume_data, risk)
        
        # Determine overall risk level
        risk = self._calculate_risk_level(risk)
        
        return risk
    
    def _assess_with_llm(self, resume_text: str, position_text: str,
                        supporting_docs: Dict = None,
                        risk: FalsificationRisk = None) -> FalsificationRisk:
        """Use LLM for falsification detection"""
        if risk is None:
            risk = FalsificationRisk()
        
        try:
            response = self.llm_client.detect_falsification_risks(
                resume_text=resume_text,
                position_text=position_text,
                supporting_docs=supporting_docs or {}
            )
            
            if response.error:
                logger.error(f"LLM falsification detection error: {response.error}")
                return risk
            
            if response.parsed_data:
                data = response.parsed_data
                risk.similarity_to_joa = float(data.get("similarity_to_joa", 0))
                risk.verbatim_joa_copying = data.get("verbatim_joa_copying", False)
                risk.date_inconsistencies = data.get("date_inconsistencies", [])
                risk.suspicious_patterns = data.get("suspicious_patterns", [])
                risk.red_flags = data.get("red_flags", [])
                risk.template_match_score = float(data.get("template_match_score", 0))
                risk.recommendation = data.get("recommendation", "")
            
            return risk
        except Exception as e:
            logger.error(f"Error in LLM falsification assessment: {str(e)}")
            return risk
    
    def _run_rule_based_checks(self, resume_text: str, position_text: str,
                              resume_data: Dict = None,
                              risk: FalsificationRisk = None) -> FalsificationRisk:
        """Run rule-based falsification checks"""
        if risk is None:
            risk = FalsificationRisk()
        
        resume_lower = resume_text.lower()
        position_lower = position_text.lower()
        
        # 1. Check JOA similarity
        similarity = self._calculate_text_similarity(resume_lower, position_lower)
        risk.similarity_to_joa = similarity * 100
        
        if risk.similarity_to_joa > self.similarity_threshold:
            risk.verbatim_joa_copying = True
            risk.red_flags.append(f"Resume has {risk.similarity_to_joa:.0f}% similarity to JOA (possible verbatim copying)")
        
        # 2. Check for template language
        template_score = self._detect_template_usage(resume_text)
        risk.template_match_score = template_score * 100
        
        if template_score > 0.7:
            risk.red_flags.append(f"Resume shows {template_score*100:.0f}% template language usage")
        
        # 3. Check for suspicious hyperbole
        suspicious_count = self._count_suspicious_keywords(resume_text)
        if suspicious_count > 5:
            risk.red_flags.append(f"Resume contains {suspicious_count} instances of hyperbolic language")
            risk.suspicious_patterns.append("Excessive use of superlatives (expert, revolutionary, genius)")
        
        # 4. Check for date inconsistencies
        if resume_data:
            date_issues = self._check_date_consistency(resume_data)
            risk.date_inconsistencies.extend(date_issues)
        
        # 5. Check for logical inconsistencies
        inconsistencies = self._detect_inconsistencies(resume_text, resume_data)
        risk.suspicious_patterns.extend(inconsistencies)
        
        return risk
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts (0-1 scale)"""
        # Use sequence matching for basic similarity
        matcher = SequenceMatcher(None, text1.split(), text2.split())
        return matcher.ratio()
    
    def _detect_template_usage(self, resume_text: str) -> float:
        """Detect usage of common resume templates (0-1 scale)"""
        resume_lower = resume_text.lower()
        
        template_matches = sum(1 for indicator in self.TEMPLATE_INDICATORS 
                             if indicator in resume_lower)
        
        max_possible = len(self.TEMPLATE_INDICATORS)
        return min(1.0, template_matches / max_possible * 2)  # Scale up for significance
    
    def _count_suspicious_keywords(self, text: str) -> int:
        """Count hyperbolic/suspicious keywords"""
        text_lower = text.lower()
        return sum(1 for keyword in self.SUSPICIOUS_KEYWORDS if keyword in text_lower)
    
    def _check_date_consistency(self, resume_data: Dict) -> List[str]:
        """Check for date inconsistencies in resume"""
        issues = []
        
        if not resume_data:
            return issues
        
        # Extract dates from experience
        experience = resume_data.get("experience", [])
        for job in experience:
            # Check for impossible date ranges
            if "duration_years" in job:
                duration = job.get("duration_years", 0)
                if duration > 60:
                    issues.append(f"Unrealistic job duration: {duration} years")
        
        # Check overall experience vs dates (if available)
        total_experience = resume_data.get("years_total_experience", 0)
        if total_experience > 100:
            issues.append(f"Unrealistic total experience: {total_experience} years")
        
        return issues
    
    def _detect_inconsistencies(self, resume_text: str, resume_data: Dict = None) -> List[str]:
        """Detect logical inconsistencies"""
        issues = []
        
        if not resume_data:
            return issues
        
        # Check for graduation year vs experience
        education = resume_data.get("education", [])
        experience = resume_data.get("experience", [])
        
        if education and experience:
            latest_graduation = max((e.get("graduation_year", 0) for e in education), default=0)
            total_experience = resume_data.get("years_total_experience", 0)
            
            if latest_graduation > 0:
                years_since_graduation = 2024 - latest_graduation
                if total_experience > years_since_graduation + 5:
                    issues.append(f"Experience ({total_experience} years) exceeds years since graduation ({years_since_graduation} years)")
        
        return issues
    
    def _calculate_risk_level(self, risk: FalsificationRisk) -> FalsificationRisk:
        """Determine overall risk level based on findings"""
        risk_score = 0
        
        # Similarity to JOA (0-40 points)
        if risk.similarity_to_joa > 95:
            risk_score += 40
        elif risk.similarity_to_joa > 90:
            risk_score += 30
        elif risk.similarity_to_joa > 80:
            risk_score += 15
        
        # Verbatim copying (0-30 points)
        if risk.verbatim_joa_copying:
            risk_score += 30
        
        # Red flags (0-20 points)
        risk_score += min(20, len(risk.red_flags) * 5)
        
        # Date inconsistencies (0-10 points)
        if risk.date_inconsistencies:
            risk_score += 10
        
        # Determine risk level
        if risk_score >= 80:
            risk.risk_level = RiskLevel.CRITICAL
            risk.verification_required = True
            risk.recommendation = "CRITICAL RISK: Recommend rejection pending investigation"
        elif risk_score >= 60:
            risk.risk_level = RiskLevel.HIGH
            risk.verification_required = True
            risk.recommendation = "HIGH RISK: Recommend additional verification before qualification"
        elif risk_score >= 40:
            risk.risk_level = RiskLevel.MEDIUM
            risk.recommendation = "MEDIUM RISK: Recommend review by hiring specialist"
        else:
            risk.risk_level = RiskLevel.LOW
            risk.recommendation = "LOW RISK: Proceed with normal screening"
        
        return risk
    
    def flag_suspicious_candidates(self, risks: List[FalsificationRisk]) -> List[FalsificationRisk]:
        """Filter and return only high/critical risk candidates"""
        return [r for r in risks if r.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]]


def create_falsification_detector(llm_client=None, similarity_threshold: int = 90) -> FalsificationDetector:
    """Factory function to create falsification detector"""
    return FalsificationDetector(llm_client=llm_client, similarity_threshold=similarity_threshold)
