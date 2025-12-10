"""
Qualification Matching Engine - Scores and rates candidates against position requirements
"""
import logging
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class QualificationStatus(Enum):
    """Qualification status of candidate"""
    QUALIFIED = "Qualified"
    NOT_QUALIFIED = "Not Qualified"
    CONDITIONAL = "Conditional"
    REQUIRES_REVIEW = "Requires Review"


@dataclass
class CompetencyRating:
    """Rating for a single competency"""
    competency_name: str
    rating: int  # 1-5 scale
    evidence: str
    page_reference: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "competency": self.competency_name,
            "rating": self.rating,
            "evidence": self.evidence,
            "page_reference": self.page_reference
        }


@dataclass
class QualificationAssessment:
    """Complete qualification assessment for a candidate"""
    applicant_id: str
    position_id: str
    overall_score: float = 0.0  # 0-100
    status: QualificationStatus = QualificationStatus.REQUIRES_REVIEW
    confidence_level: float = 0.0  # 0-1
    competency_ratings: List[CompetencyRating] = field(default_factory=list)
    keyword_match_percentage: float = 0.0
    strengths: List[str] = field(default_factory=list)
    gaps: List[str] = field(default_factory=list)
    recommendation: str = ""
    evidence_summary: List[str] = field(default_factory=list)
    assessment_notes: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "applicant_id": self.applicant_id,
            "position_id": self.position_id,
            "overall_score": self.overall_score,
            "status": self.status.value,
            "confidence_level": self.confidence_level,
            "competency_ratings": [r.to_dict() for r in self.competency_ratings],
            "keyword_match_percentage": self.keyword_match_percentage,
            "strengths": self.strengths,
            "gaps": self.gaps,
            "recommendation": self.recommendation,
            "evidence_summary": self.evidence_summary,
            "assessment_notes": self.assessment_notes
        }


class QualificationMatcher:
    """Matches applicant qualifications against position requirements"""
    
    def __init__(self, llm_client=None, score_threshold: int = 70):
        self.llm_client = llm_client
        self.score_threshold = score_threshold
        self.assessments: Dict[str, QualificationAssessment] = {}
    
    def assess_candidate(self, applicant_profile: 'ApplicantProfile', 
                        position_profile: 'PositionProfile') -> QualificationAssessment:
        """
        Assess candidate qualifications against position requirements.
        Use LLM for detailed matching or manual scoring if LLM unavailable.
        """
        assessment = QualificationAssessment(
            applicant_id=applicant_profile.applicant_id,
            position_id=position_profile.position_id
        )
        
        # Validate required data
        if not applicant_profile.resume_data:
            assessment.recommendation = "Cannot assess: Resume data not extracted"
            assessment.status = QualificationStatus.REQUIRES_REVIEW
            return assessment
        
        if not position_profile.competencies:
            assessment.recommendation = "Cannot assess: Position requirements not extracted"
            assessment.status = QualificationStatus.REQUIRES_REVIEW
            return assessment
        
        # Use LLM for matching if available
        if self.llm_client:
            assessment = self._assess_with_llm(
                applicant_profile, position_profile, assessment
            )
        else:
            # Fallback to keyword-based matching
            assessment = self._assess_with_keyword_matching(
                applicant_profile, position_profile, assessment
            )
        
        # Determine qualification status
        if assessment.overall_score >= self.score_threshold:
            assessment.status = QualificationStatus.QUALIFIED
        elif assessment.overall_score >= self.score_threshold - 15:
            assessment.status = QualificationStatus.CONDITIONAL
        else:
            assessment.status = QualificationStatus.NOT_QUALIFIED
        
        self.assessments[applicant_profile.applicant_id] = assessment
        return assessment
    
    def _assess_with_llm(self, applicant_profile, position_profile, 
                        assessment: QualificationAssessment) -> QualificationAssessment:
        """Use LLM for detailed qualification matching"""
        try:
            position_text = ""
            if position_profile.requirements_document:
                position_text = position_profile.requirements_document.content[:3000]
            
            response = self.llm_client.match_resume_to_requirements(
                resume_data=applicant_profile.resume_data,
                requirements=position_profile.to_dict(),
                position_text=position_text
            )
            
            if response.error:
                logger.error(f"LLM matching error: {response.error}")
                return self._assess_with_keyword_matching(
                    applicant_profile, position_profile, assessment
                )
            
            # Extract LLM assessment
            if response.parsed_data:
                data = response.parsed_data
                assessment.overall_score = float(data.get("overall_qualification_score", 0))
                assessment.confidence_level = float(data.get("confidence_level", 0.5))
                assessment.keyword_match_percentage = float(data.get("keyword_match_percentage", 0))
                assessment.recommendation = data.get("recommendation_justification", "")
                assessment.strengths = data.get("key_strengths", [])
                assessment.gaps = data.get("gaps", [])
                
                # Parse competency ratings
                for rating_data in data.get("competency_ratings", []):
                    rating = CompetencyRating(
                        competency_name=rating_data.get("competency", ""),
                        rating=int(rating_data.get("rating", 1)),
                        evidence=rating_data.get("evidence", "")
                    )
                    assessment.competency_ratings.append(rating)
            
            return assessment
        except Exception as e:
            logger.error(f"Error in LLM assessment: {str(e)}")
            return self._assess_with_keyword_matching(
                applicant_profile, position_profile, assessment
            )
    
    def _assess_with_keyword_matching(self, applicant_profile, position_profile,
                                     assessment: QualificationAssessment) -> QualificationAssessment:
        """Fallback keyword-based qualification matching"""
        resume_text = json.dumps(applicant_profile.resume_data).lower() if applicant_profile.resume_data else ""
        position_keywords = position_profile.keywords
        
        # Calculate keyword match
        matched_keywords = []
        for keyword in position_keywords:
            if keyword.lower() in resume_text:
                matched_keywords.append(keyword)
        
        keyword_match_pct = (len(matched_keywords) / len(position_keywords) * 100) if position_keywords else 0
        assessment.keyword_match_percentage = keyword_match_pct
        
        # Rate competencies based on keywords
        for competency in position_profile.competencies:
            comp_name = competency.get("name", "Unknown")
            comp_keywords = competency.get("examples", [])
            
            # Simple matching
            matches = sum(1 for kw in comp_keywords if kw.lower() in resume_text)
            rating = min(5, max(1, (matches / len(comp_keywords) * 5))) if comp_keywords else 1
            
            competency_rating = CompetencyRating(
                competency_name=comp_name,
                rating=int(rating),
                evidence=f"Matched {matches}/{len(comp_keywords)} keywords"
            )
            assessment.competency_ratings.append(competency_rating)
        
        # Calculate overall score
        if assessment.competency_ratings:
            avg_rating = sum(r.rating for r in assessment.competency_ratings) / len(assessment.competency_ratings)
            assessment.overall_score = (avg_rating / 5.0) * 100
        else:
            assessment.overall_score = keyword_match_pct
        
        assessment.confidence_level = 0.6  # Lower confidence for keyword-based matching
        assessment.recommendation = self._generate_recommendation(assessment, position_profile)
        
        return assessment
    
    def _generate_recommendation(self, assessment: QualificationAssessment,
                                position_profile) -> str:
        """Generate recommendation text based on assessment"""
        if assessment.overall_score >= 85:
            return f"Strong match ({assessment.overall_score:.0f}%). Candidate demonstrates clear competency in key areas."
        elif assessment.overall_score >= self.score_threshold:
            return f"Adequate match ({assessment.overall_score:.0f}%). Candidate meets minimum requirements with some gaps."
        elif assessment.overall_score >= self.score_threshold - 15:
            return f"Marginal match ({assessment.overall_score:.0f}%). Candidate may qualify with clarification of experience."
        else:
            return f"Does not meet requirements ({assessment.overall_score:.0f}%). Significant gaps in required competencies."
    
    def rank_candidates(self, assessments: List[QualificationAssessment]) -> List[QualificationAssessment]:
        """Rank candidates by overall score (descending)"""
        sorted_assessments = sorted(assessments, key=lambda x: x.overall_score, reverse=True)
        return sorted_assessments
    
    def get_qualified_candidates(self, assessments: List[QualificationAssessment]) -> List[QualificationAssessment]:
        """Filter only qualified candidates"""
        return [a for a in assessments if a.status in [QualificationStatus.QUALIFIED, QualificationStatus.CONDITIONAL]]
    
    def generate_summary_report(self, assessments: List[QualificationAssessment],
                               position_profile: 'PositionProfile') -> Dict:
        """Generate summary report of all assessments"""
        qualified = self.get_qualified_candidates(assessments)
        ranked = self.rank_candidates(assessments)
        
        return {
            "position_id": position_profile.position_id,
            "position_title": position_profile.title,
            "total_applicants": len(assessments),
            "qualified_count": len(qualified),
            "not_qualified_count": len(assessments) - len(qualified),
            "top_candidate": ranked[0].applicant_id if ranked else None,
            "top_score": ranked[0].overall_score if ranked else 0,
            "average_score": sum(a.overall_score for a in assessments) / len(assessments) if assessments else 0,
            "qualified_candidates": [a.applicant_id for a in qualified],
            "rankings": [
                {
                    "rank": i + 1,
                    "applicant_id": a.applicant_id,
                    "score": a.overall_score,
                    "status": a.status.value
                }
                for i, a in enumerate(ranked)
            ]
        }


def create_qualification_matcher(llm_client=None, score_threshold: int = 70) -> QualificationMatcher:
    """Factory function to create qualification matcher"""
    return QualificationMatcher(llm_client=llm_client, score_threshold=score_threshold)
