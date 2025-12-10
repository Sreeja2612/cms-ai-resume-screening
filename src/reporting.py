"""
Reporting Module - Generates screening reports and rankings
"""
import logging
import json
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates comprehensive screening reports"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_candidate_report(self, candidate_data: Dict, 
                                  qualification_assessment: 'QualificationAssessment',
                                  hiring_priority: 'HiringPriority',
                                  falsification_risk: 'FalsificationRisk') -> Dict:
        """Generate comprehensive report for a single candidate"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "applicant_id": candidate_data.get("applicant_id", "UNKNOWN"),
            "applicant_name": candidate_data.get("name", "UNKNOWN"),
            "position_id": qualification_assessment.position_id,
            
            # Qualification Section
            "qualification": {
                "overall_score": qualification_assessment.overall_score,
                "status": qualification_assessment.status.value,
                "confidence": qualification_assessment.confidence_level,
                "competencies": [r.to_dict() for r in qualification_assessment.competency_ratings],
                "keyword_match": qualification_assessment.keyword_match_percentage,
                "strengths": qualification_assessment.strengths,
                "gaps": qualification_assessment.gaps,
                "recommendation": qualification_assessment.recommendation
            },
            
            # Hiring Priority Section
            "hiring_priority": {
                "priority_group": hiring_priority.priority_group.value,
                "preference_points": hiring_priority.total_preference_points,
                "veterans_preference": hiring_priority.veterans_preference.preference_type,
                "ctap_eligible": hiring_priority.ctap_eligibility.is_eligible,
                "ictap_eligible": hiring_priority.ictap_eligibility.is_eligible,
                "verification_status": hiring_priority.verification_status,
                "notes": hiring_priority.notes
            },
            
            # Falsification Risk Section
            "falsification_risk": falsification_risk.to_dict(),
            
            # Overall Recommendation
            "overall_recommendation": self._generate_overall_recommendation(
                qualification_assessment, hiring_priority, falsification_risk
            ),
            
            # Next Steps
            "next_steps": self._determine_next_steps(
                qualification_assessment, hiring_priority, falsification_risk
            )
        }
        
        return report
    
    def _generate_overall_recommendation(self, qualification, priority, falsification) -> str:
        """Generate overall recommendation based on all factors"""
        recommendations = []
        
        # Falsification check first
        if falsification.risk_level.value in ["high", "critical"]:
            return f"RECOMMEND REJECTION: {falsification.recommendation}"
        
        # Qualification status
        if qualification.status.value == "Qualified":
            # Now consider priority
            priority_text = f" as {priority.priority_group.value}"
            if priority.total_preference_points > 0:
                priority_text += f" (+{priority.total_preference_points} preference points)"
            
            if qualification.overall_score >= 85:
                return f"RECOMMEND QUALIFICATION{priority_text}: Strong match with high confidence"
            else:
                return f"RECOMMEND QUALIFICATION{priority_text}: Meets requirements with adequate confidence"
        
        elif qualification.status.value == "Conditional":
            return f"RECOMMEND CONDITIONAL QUALIFICATION: Proceed with caution; candidate may need clarification interview"
        
        else:
            return f"RECOMMEND NON-QUALIFICATION: Significant gaps in required competencies"
    
    def _determine_next_steps(self, qualification, priority, falsification) -> List[str]:
        """Determine next steps in hiring process"""
        steps = []
        
        # Falsification handling
        if falsification.verification_required:
            steps.append(f"URGENT: Verify resume authenticity - {falsification.recommendation}")
        
        # Verification needs
        if priority.verification_status == "pending":
            steps.append("Verify hiring priority status (CTAP/ICTAP/Veterans' Preference)")
        
        # Additional documentation
        if qualification.gaps:
            steps.append("Request clarification on experience gaps during interview")
        
        # Standard next steps
        if qualification.status.value == "Qualified":
            steps.append("Schedule phone screening interview")
            steps.append("Conduct background check")
            steps.append("Prepare for hiring manager review")
        
        # Final review
        steps.append("Human review and approval before sending to hiring manager")
        
        return steps
    
    def generate_position_summary_report(self, position_data: Dict,
                                        all_assessments: List['QualificationAssessment'],
                                        all_priorities: List['HiringPriority'],
                                        all_risks: List['FalsificationRisk']) -> Dict:
        """Generate summary report for all applicants for a position"""
        qualified = [a for a in all_assessments if a.status.value == "Qualified"]
        ranked = sorted(all_assessments, key=lambda x: x.overall_score, reverse=True)
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "position_id": position_data.get("position_id", "UNKNOWN"),
            "position_title": position_data.get("title", "UNKNOWN"),
            
            "summary": {
                "total_applicants": len(all_assessments),
                "qualified_count": len(qualified),
                "not_qualified_count": len(all_assessments) - len(qualified),
                "average_score": sum(a.overall_score for a in all_assessments) / len(all_assessments) if all_assessments else 0,
                "high_risk_count": sum(1 for r in all_risks if r.risk_level.value in ["high", "critical"]),
            },
            
            "priority_breakdown": self._breakdown_by_priority(all_priorities),
            
            "top_candidates": [
                {
                    "rank": i + 1,
                    "applicant_id": a.applicant_id,
                    "score": a.overall_score,
                    "status": a.status.value,
                    "priority_group": [p.priority_group.value for p in all_priorities if p.applicant_id == a.applicant_id][0] if any(p.applicant_id == a.applicant_id for p in all_priorities) else "GENERAL"
                }
                for i, a in enumerate(ranked[:10])
            ],
            
            "qualified_candidates": {
                "count": len(qualified),
                "applicants": [
                    {
                        "applicant_id": a.applicant_id,
                        "score": a.overall_score,
                        "priority_group": [p.priority_group.value for p in all_priorities if p.applicant_id == a.applicant_id][0] if any(p.applicant_id == a.applicant_id for p in all_priorities) else "GENERAL",
                        "preference_points": [p.total_preference_points for p in all_priorities if p.applicant_id == a.applicant_id][0] if any(p.applicant_id == a.applicant_id for p in all_priorities) else 0
                    }
                    for a in sorted(qualified, key=lambda x: x.overall_score, reverse=True)
                ]
            },
            
            "flagged_candidates": [
                {
                    "applicant_id": r.to_dict() if hasattr(r, 'applicant_id') else "UNKNOWN",
                    "risk_level": r.risk_level.value,
                    "recommendation": r.recommendation
                }
                for r in [r for r in all_risks if r.risk_level.value in ["high", "critical"]]
            ]
        }
        
        return report
    
    def _breakdown_by_priority(self, priorities: List['HiringPriority']) -> Dict:
        """Breakdown of candidates by priority group"""
        breakdown = {}
        
        for priority in priorities:
            group = priority.priority_group.value
            if group not in breakdown:
                breakdown[group] = 0
            breakdown[group] += 1
        
        return breakdown
    
    def save_candidate_report(self, report: Dict, filename: str = None) -> str:
        """Save candidate report to file"""
        if not filename:
            applicant_id = report.get("applicant_id", "unknown")
            filename = f"candidate_report_{applicant_id}.json"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved candidate report to {filepath}")
        return str(filepath)
    
    def save_position_summary_report(self, report: Dict, filename: str = None) -> str:
        """Save position summary report to file"""
        if not filename:
            position_id = report.get("position_id", "unknown")
            filename = f"position_summary_{position_id}.json"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved position summary report to {filepath}")
        return str(filepath)
    
    def export_to_csv(self, assessments: List['QualificationAssessment'], 
                     priorities: List['HiringPriority'],
                     filename: str = "screening_results.csv") -> str:
        """Export results to CSV for spreadsheet review"""
        try:
            import csv
        except ImportError:
            logger.error("CSV export requires csv module")
            return ""
        
        filepath = self.output_dir / filename
        
        # Create mapping of assessments and priorities
        app_id_to_priority = {p.applicant_id: p for p in priorities}
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'Applicant ID', 'Qualification Score', 'Status', 'Priority Group',
                'Preference Points', 'Keyword Match %', 'Recommendation'
            ])
            writer.writeheader()
            
            for assessment in sorted(assessments, key=lambda x: x.overall_score, reverse=True):
                priority = app_id_to_priority.get(assessment.applicant_id)
                writer.writerow({
                    'Applicant ID': assessment.applicant_id,
                    'Qualification Score': f"{assessment.overall_score:.1f}",
                    'Status': assessment.status.value,
                    'Priority Group': priority.priority_group.value if priority else 'GENERAL',
                    'Preference Points': priority.total_preference_points if priority else 0,
                    'Keyword Match %': f"{assessment.keyword_match_percentage:.0f}",
                    'Recommendation': assessment.recommendation[:50] + "..." if len(assessment.recommendation) > 50 else assessment.recommendation
                })
        
        logger.info(f"Exported results to {filepath}")
        return str(filepath)


def create_report_generator(output_dir: str = "output") -> ReportGenerator:
    """Factory function to create report generator"""
    return ReportGenerator(output_dir=output_dir)
