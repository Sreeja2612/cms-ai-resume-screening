"""
Resume Screening Pilot - Quick Start Guide
Run the demo in 30 seconds
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

# Configure for demo mode
os.environ["GROK_API_KEY"] = "demo-key"

if __name__ == "__main__":
    print("\n" + "="*70)
    print("RESUME SCREENING PILOT - QUICK START")
    print("="*70 + "\n")
    
    print("Importing components...")
    from main import ResomeScreeningPilot
    
    print("Initializing screening system (demo mode)...")
    pilot = ResomeScreeningPilot(demo_mode=True)
    
    print("Running demo scenario...")
    print("  - Loading sample HR Specialist position")
    print("  - Processing sample applicant (John Smith)")
    print("  - Assessing qualifications")
    print("  - Evaluating hiring priorities")
    print("  - Detecting falsification risks")
    print("  - Generating reports...\n")
    
    # Run demo
    results = pilot.run_demo_scenario()
    
    # Print results
    print("\n" + "="*70)
    print("RESULTS")
    print("="*70 + "\n")
    
    print("Generated Reports:")
    if results.get("summary_report_path"):
        print(f"✓ Summary Report: {results['summary_report_path']}")
    
    if results.get("candidate_reports"):
        for report in results['candidate_reports']:
            print(f"✓ Candidate Report: {report}")
    
    if results.get("csv_export_path"):
        print(f"✓ CSV Export: {results['csv_export_path']}")
    
    print("\n" + "="*70)
    print("Demo complete! Open the reports in output/ directory to review.")
    print("="*70 + "\n")
