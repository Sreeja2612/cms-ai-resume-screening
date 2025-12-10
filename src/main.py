"""
Main CLI Interface for Resume Screening Pilot
Orchestrates the complete screening workflow
"""
import logging
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    PROJECT_ROOT, DATA_DIR, OUTPUT_DIR, DEMO_MODE,
    QUALIFICATION_SCORE_THRESHOLD, DEMO_RESPONSE_DELAY
)
from src.llm_integration import create_llm_client
from src.document_processor import (
    create_document_processor, DocumentType, 
    ApplicantProfile, PositionProfile
)
from src.qualification_matcher import create_qualification_matcher
from src.hiring_priority import create_hiring_priority_evaluator
from src.falsification_detector import create_falsification_detector
from src.reporting import create_report_generator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ResomeScreeningPilot:
    """Main orchestrator for resume screening workflow"""
    
    def __init__(self, demo_mode: bool = True):
        """Initialize all components"""
        self.demo_mode = demo_mode
        logger.info(f"Initializing Resume Screening Pilot (demo_mode={demo_mode})")
        
        # Initialize components
        self.llm_client = create_llm_client(demo_mode=demo_mode)
        self.doc_processor = create_document_processor(llm_client=self.llm_client)
        self.qualifier = create_qualification_matcher(llm_client=self.llm_client)
        self.priority_evaluator = create_hiring_priority_evaluator(llm_client=self.llm_client)
        self.falsification_detector = create_falsification_detector(llm_client=self.llm_client)
        self.report_generator = create_report_generator(output_dir=str(OUTPUT_DIR))
        
        # Data storage
        self.positions: Dict[str, PositionProfile] = {}
        self.applicants: Dict[str, ApplicantProfile] = {}
    
    def screen_position(self, position_id: str, position_joa_path: str,
                       applicant_data: List[Dict]) -> Dict:
        """
        Screen applicants for a specific position
        
        Args:
            position_id: Unique position identifier
            position_joa_path: Path to position description/JOA file
            applicant_data: List of dicts with applicant_id and document paths
        
        Returns:
            Screening results with rankings and recommendations
        """
        logger.info(f"Starting screening for position: {position_id}")
        
        # Step 1: Process position requirements
        logger.info("Step 1: Processing position requirements...")
        position = self._process_position(position_id, position_joa_path)
        self.positions[position_id] = position
        
        if position.processing_errors:
            logger.warning(f"Errors processing position: {position.processing_errors}")
        
        # Step 2: Process applicants
        logger.info(f"Step 2: Processing {len(applicant_data)} applicants...")
        applicants = self._process_applicants(applicant_data)
        self.applicants.update({a.applicant_id: a for a in applicants})
        
        # Step 3: Assess qualifications
        logger.info("Step 3: Assessing qualifications...")
        assessments = self._assess_qualifications(applicants, position)
        
        # Step 4: Evaluate hiring priorities
        logger.info("Step 4: Evaluating hiring priorities...")
        priorities = self._evaluate_priorities(applicants, assessments)
        
        # Step 5: Detect falsifications
        logger.info("Step 5: Detecting potential falsifications...")
        risks = self._detect_falsifications(applicants, position)
        
        # Step 6: Generate reports
        logger.info("Step 6: Generating reports...")
        results = {
            "position_id": position_id,
            "position_title": position.title,
            "assessments": [a.to_dict() for a in assessments],
            "priorities": [p.to_dict() for p in priorities],
            "risks": [r.to_dict() for r in risks],
        }
        
        # Generate position summary report
        summary = self.report_generator.generate_position_summary_report(
            position.to_dict(), assessments, priorities, risks
        )
        report_path = self.report_generator.save_position_summary_report(summary)
        results["summary_report_path"] = report_path
        
        # Generate individual candidate reports
        candidate_reports = []
        for applicant in applicants:
            assessment = next((a for a in assessments if a.applicant_id == applicant.applicant_id), None)
            priority = next((p for p in priorities if p.applicant_id == applicant.applicant_id), None)
            risk = next((r for r in risks if hasattr(r, 'applicant_id') and r.applicant_id == applicant.applicant_id), None)
            
            if assessment and priority and risk:
                candidate_report = self.report_generator.generate_candidate_report(
                    applicant.to_dict(), assessment, priority, risk
                )
                report_path = self.report_generator.save_candidate_report(candidate_report)
                candidate_reports.append(report_path)
        
        results["candidate_reports"] = candidate_reports
        
        # Export to CSV
        csv_path = self.report_generator.export_to_csv(
            assessments, priorities,
            filename=f"screening_results_{position_id}.csv"
        )
        results["csv_export_path"] = csv_path
        
        logger.info(f"Screening complete for position {position_id}")
        logger.info(f"Summary report: {report_path}")
        
        return results
    
    def _process_position(self, position_id: str, joa_path: str) -> PositionProfile:
        """Process and extract position requirements"""
        position = PositionProfile(position_id=position_id)
        
        try:
            # Load document
            doc = self.doc_processor.load_document(joa_path, DocumentType.POSITION_DESCRIPTION)
            
            # Process with LLM
            doc = self.doc_processor.process_position_description(doc)
            
            position.add_requirements_document(doc)
            
            logger.info(f"Position {position_id}: Extracted {len(position.competencies)} competencies")
        except Exception as e:
            logger.error(f"Error processing position: {str(e)}")
            position.processing_errors.append(str(e))
        
        return position
    
    def _process_applicants(self, applicant_data: List[Dict]) -> List[ApplicantProfile]:
        """Process all applicants and their documents"""
        applicants = []
        
        for app_info in applicant_data:
            applicant_id = app_info.get("applicant_id")
            name = app_info.get("name", "")
            
            applicant = ApplicantProfile(applicant_id, name)
            
            # Process resume
            if "resume_path" in app_info:
                doc = self.doc_processor.load_document(
                    app_info["resume_path"], DocumentType.RESUME
                )
                doc = self.doc_processor.process_resume(doc)
                applicant.add_document(doc)
            
            # Process SF-50
            if "sf50_path" in app_info:
                doc = self.doc_processor.load_document(
                    app_info["sf50_path"], DocumentType.SF50
                )
                doc = self.doc_processor.process_sf50(doc)
                applicant.add_document(doc)
            
            # Process DD-214
            if "dd214_path" in app_info:
                doc = self.doc_processor.load_document(
                    app_info["dd214_path"], DocumentType.DD214
                )
                doc = self.doc_processor.process_dd214(doc)
                applicant.add_document(doc)
            
            # Check for required documents
            has_required, missing = applicant.has_required_documents()
            if not has_required:
                applicant.processing_errors.append(f"Missing required documents: {missing}")
            
            applicants.append(applicant)
            logger.info(f"Processed applicant {applicant_id}: {len(applicant.documents)} documents")
        
        return applicants
    
    def _assess_qualifications(self, applicants: List[ApplicantProfile],
                              position: PositionProfile) -> List:
        """Assess qualifications for all applicants"""
        assessments = []
        
        for applicant in applicants:
            if applicant.processing_errors:
                logger.warning(f"Skipping {applicant.applicant_id}: {applicant.processing_errors}")
                continue
            
            assessment = self.qualifier.assess_candidate(applicant, position)
            assessments.append(assessment)
            logger.info(f"{applicant.applicant_id}: Score {assessment.overall_score:.1f} - {assessment.status.value}")
        
        return assessments
    
    def _evaluate_priorities(self, applicants: List[ApplicantProfile],
                           assessments: List) -> List:
        """Evaluate hiring priorities for all applicants"""
        priorities = []
        
        # Create mapping for easy lookup
        assessment_map = {a.applicant_id: a for a in assessments}
        
        for applicant in applicants:
            assessment = assessment_map.get(applicant.applicant_id)
            score = assessment.overall_score if assessment else 0
            
            priority = self.priority_evaluator.evaluate_priority(applicant, score)
            priorities.append(priority)
            logger.info(f"{applicant.applicant_id}: Priority group {priority.priority_group.value}")
        
        return priorities
    
    def _detect_falsifications(self, applicants: List[ApplicantProfile],
                             position: PositionProfile) -> List:
        """Detect falsification risks for all applicants"""
        risks = []
        
        position_text = position.requirements_document.content if position.requirements_document else ""
        
        for applicant in applicants:
            if not applicant.resume_data:
                continue
            
            resume_text = applicant.documents[DocumentType.RESUME].content if DocumentType.RESUME in applicant.documents else ""
            
            risk = self.falsification_detector.assess_falsification_risk(
                resume_text=resume_text,
                position_text=position_text,
                resume_data=applicant.resume_data
            )
            
            # Add applicant_id for tracking
            risk.applicant_id = applicant.applicant_id
            risks.append(risk)
            
            if risk.risk_level.value != "low":
                logger.warning(f"{applicant.applicant_id}: {risk.risk_level.value.upper()} falsification risk")
        
        return risks
    
    def run_demo_scenario(self) -> Dict:
        """Run complete demo scenario with sample data"""
        logger.info("=" * 70)
        logger.info("RUNNING RESUME SCREENING PILOT - DEMO SCENARIO")
        logger.info("=" * 70)
        
        # Sample applicant data
        applicant_data = [
            {
                "applicant_id": "APP-001",
                "name": "John Smith",
                "resume_path": str(DATA_DIR / "sample_applicants" / "john_smith_resume.txt"),
                "sf50_path": str(DATA_DIR / "sample_documents" / "john_smith_sf50.txt"),
                "dd214_path": str(DATA_DIR / "sample_documents" / "john_smith_dd214.txt"),
            }
        ]
        
        # Run screening
        results = self.screen_position(
            position_id="POS-HR-2024-001",
            position_joa_path=str(DATA_DIR / "sample_positions" / "hr_specialist_joa.txt"),
            applicant_data=applicant_data
        )
        
        logger.info("=" * 70)
        logger.info("DEMO SCENARIO COMPLETE")
        logger.info("=" * 70)
        
        return results


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Resume Screening Pilot - AI-Integrated Hiring System"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=True,
        help="Run demo scenario (default: True)"
    )
    parser.add_argument(
        "--position-id",
        help="Position ID for screening"
    )
    parser.add_argument(
        "--joa-path",
        help="Path to position description/JOA file"
    )
    parser.add_argument(
        "--applicants-json",
        help="Path to JSON file with applicant data"
    )
    
    args = parser.parse_args()
    
    # Initialize pilot
    pilot = ResomeScreeningPilot(demo_mode=DEMO_MODE)
    
    if args.demo or (not args.position_id or not args.joa_path):
        # Run demo scenario
        results = pilot.run_demo_scenario()
        
        # Print summary
        print("\n" + "="*70)
        print("SCREENING RESULTS SUMMARY")
        print("="*70)
        print(json.dumps(results.get("summary_report_path"), indent=2))
        
        # Print file paths
        print("\nGenerated Reports:")
        if results.get("summary_report_path"):
            print(f"  Summary: {results['summary_report_path']}")
        if results.get("candidate_reports"):
            for report in results['candidate_reports']:
                print(f"  Candidate: {report}")
        if results.get("csv_export_path"):
            print(f"  CSV Export: {results['csv_export_path']}")
    else:
        # Run custom screening
        try:
            applicants = json.load(open(args.applicants_json)) if args.applicants_json else []
        except:
            print("Error: Invalid applicants JSON file")
            sys.exit(1)
        
        results = pilot.screen_position(
            position_id=args.position_id,
            position_joa_path=args.joa_path,
            applicant_data=applicants
        )
        
        print(json.dumps(results, indent=2, default=str))


if __name__ == "__main__":
    main()
