# CMS AI Resume Screening Pilot

## Overview

The CMS AI Resume Screening Pilot demonstrates how artificial intelligence can automate the highly manual resume evaluation and candidate qualification workflow currently performed by CMS HR specialists. Using dummy CMS-like data, this pilot shows:

- ✅ Automated extraction of competencies from Position Descriptions (PDs)
- ✅ Automated extraction of experience and evidence from resumes
- ✅ Automated detection of CTAP, ICTAP, and Veteran preference indicators
- ✅ Automated scoring based on CMS hiring rules
- ✅ Automated ranking of candidates with transparent explanations
- ✅ Side-by-side comparison of current manual process vs automated process
- ✅ Interactive web UI for easy evaluation

**Status**: Non-integrated, low-risk demonstration. This pilot is intended only to demonstrate capability.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Web Dashboard

```bash
streamlit run app.py
```

This opens the interactive Streamlit dashboard in your browser (typically http://localhost:8501)

### 3. Upload Documents

In the dashboard:
1. Upload a **Position Description** (TXT/PDF)
2. Upload **Resumes** for candidates (TXT/PDF, multiple OK)
3. Optionally upload **SF-50** and **DD-214** for each candidate
4. Click **"Run Evaluation"** button
5. View ranked results in the **"View Results"** tab

### 4. Export Results

- Download rankings as **CSV** for spreadsheet review
- Download full report as **JSON** for detailed analysis
- View individual candidate assessments with competency breakdowns

## Pilot Workflow

### Step 1: Data Upload
Users provide:
- **Position Description (PD)** - Job requirements, competencies, qualifications
- **Candidate Resumes** - Work history, education, skills
- **SF-50** (Optional) - Federal employment status, CTAP/ICTAP indicators
- **DD-214** (Optional) - Military service, Veteran preference verification

### Step 2: AI Extraction
The system automatically reads documents and extracts:
- **From PD**: Competencies, keywords, minimum qualifications, required grade level
- **From Resume**: Job titles, experience years, key duties, education, skills
- **From SF-50**: Federal status, current grade, time-in-grade, CTAP/ICTAP eligibility
- **From DD-214**: Service branch, character of service, disability rating, Veteran status

### Step 3: Priority + Scoring Logic
The CMS Scoring Engine applies:
- **Competency Scoring**: Weighted assessment (1-5 scale) of:
  - Attention to Detail (20%)
  - Customer Service (15%)
  - Oral Communication (15%)
  - Problem Solving (20%)
  - Federal Hiring Knowledge (30%)
- **Well-Qualified Determination**: Score ≥ 85 = Well-Qualified
- **CTAP Priority**: Surplus/displaced status + well-qualified
- **ICTAP Priority**: Separated within window + well-qualified
- **Veterans' Preference**: 10-point (disabled) or 5-point (standard)

### Step 4: Ranked Output
Results show:
- **Ranked Candidate Table** with scores, status, priority group, preference points
- **Individual Assessments** with evidence snippets and competency breakdowns
- **Heatmaps** showing competency match strength
- **Falsification Risk** assessment
- **CSV Export** for hiring manager review
- **JSON Export** for detailed analysis

## System Architecture

```
INPUT LAYER
├── Position Description (TXT/PDF)
├── Candidate Resumes (TXT/PDF)
├── SF-50 Forms (Optional)
└── DD-214 Documents (Optional)
         ↓
EXTRACTION LAYER (LLM-powered)
├── Extract competencies & requirements from PD
├── Extract experience & evidence from resumes
├── Extract federal status from SF-50
└── Extract Veteran status from DD-214
         ↓
SCORING ENGINE (Rules-based)
├── Calculate qualification scores (0-100)
├── Apply CTAP/ICTAP/Veterans rules
├── Determine well-qualified status
└── Calculate ranking scores
         ↓
OUTPUT LAYER (Streamlit UI)
├── Display ranked candidates
├── Show competency assessments
├── Highlight priority groups
└── Enable CSV/JSON export
```

## Features

### Web Dashboard (Streamlit)
- **File Upload Interface**: Drag-and-drop or click to upload documents
- **Run Evaluation Button**: Triggers AI scoring pipeline
- **Results Table**: Ranked candidates with scores and priorities
- **Individual Details**: Competency ratings, evidence snippets, priority info
- **Heatmaps**: Visual representation of competency matches
- **Risk Assessment**: Falsification detection results
- **Export Options**: CSV and JSON downloads

### Scoring & Evaluation
- **Non-Inferential Matching**: Only uses explicit text from resumes
- **Weighted Competencies**: Different weights for different skills
- **Well-Qualified Determination**: Automatic qualification level assignment
- **Federal Hiring Compliance**: CTAP, ICTAP, Veterans' Preference rules
- **Transparent Scoring**: Each decision includes supporting evidence

### Reporting
- **Candidate Assessment Report**: Individual scores and recommendations
- **Position Summary Report**: Statistics and rankings
- **CSV Export**: Spreadsheet-ready candidate list
- **JSON Export**: Full detailed report for analysis
- **Heatmaps**: Visual competency match display

## Configuration

Edit `config/settings.py` to customize:

```python
# Demo mode (testing without API calls)
DEMO_MODE = True  # False for production with real Grok API

# Scoring thresholds
QUALIFICATION_SCORE_THRESHOLD = 70  # Minimum score to qualify
WELL_QUALIFIED_THRESHOLD = 85       # Score for "well-qualified"

# API Configuration (for production)
GROK_API_KEY = "your-api-key-here"
GROK_MODEL = "grok-2"

# Falsification detection
SIMILARITY_THRESHOLD_FALSIFICATION = 90  # Flag if >90% similar to JOA
```

## Project Structure

```
resume_screening/
├── app.py                          # Streamlit web dashboard
├── quick_start.py                  # Demo launcher
├── config/
│   └── settings.py                 # Configuration
├── src/
│   ├── main.py                     # Main orchestrator
│   ├── llm_integration.py           # Grok API client
│   ├── document_processor.py        # Document extraction
│   ├── qualification_matcher.py     # Qualification assessment
│   ├── hiring_priority.py           # Priority evaluation
│   ├── falsification_detector.py    # Authenticity checking
│   ├── cms_scoring_rules.py         # CMS scoring engine
│   └── reporting.py                 # Report generation
├── data/
│   ├── sample_positions/            # Sample JOAs
│   ├── sample_applicants/           # Sample resumes
│   └── sample_documents/            # Sample SF-50, DD-214
├── output/                          # Generated reports
├── ARCHITECTURE.md                  # Detailed architecture
├── README.md                        # This file
└── requirements.txt                 # Dependencies
```

## Usage Examples

### Run the Web Dashboard (Recommended)

```bash
streamlit run app.py
```

Then:
1. Upload documents using the UI
2. Click "Run Evaluation"
3. View results and export

### Load Demo Data

In the dashboard, click the "Load Demo Data" button to automatically populate with sample CMS data.

### Command-Line Usage (Advanced)

Run demo scenario:
```bash
python -m src.main --demo
```

Run custom screening:
```bash
python -m src.main \
  --position-id POS-123 \
  --joa-path path/to/position.txt \
  --applicants-json path/to/applicants.json
```

### Programmatic Usage

```python
from src.main import ResomeScreeningPilot

# Initialize
pilot = ResomeScreeningPilot(demo_mode=False)

# Screen a position
results = pilot.screen_position(
    position_id="POS-HR-2024",
    position_joa_path="path/to/joa.txt",
    applicant_data=[
        {
            "applicant_id": "APP-001",
            "name": "John Smith",
            "resume_path": "resume.txt",
            "sf50_path": "sf50.txt",
            "dd214_path": "dd214.txt"
        }
    ]
)

# Access results
print(f"Qualified: {results['qualified_count']}")
print(f"Summary: {results['summary_report_path']}")
```

## CMS Scoring Rules

### Qualification Scores

- **85+**: Well-Qualified ✅
- **70-84**: Adequately-Qualified ⚠️
- **<70**: Not Qualified ❌

### Competency Weights

| Competency | Weight | Description |
|------------|--------|-------------|
| Attention to Detail | 20% | Careful, thorough work |
| Problem Solving | 20% | Analytical thinking |
| Federal Hiring Knowledge | 30% | OPM regulations, hiring rules |
| Oral Communication | 15% | Clear verbal communication |
| Customer Service | 15% | Professional stakeholder interaction |

### Priority Ranking

1. **CTAP** - Career Transition Assistance Plan (highest priority if well-qualified)
2. **ICTAP** - Interagency Career Transition Assistance Plan (if well-qualified)
3. **Veterans 10-Point** - Disabled Veterans (10 points)
4. **Veterans 5-Point** - Non-Disabled Veterans (5 points)
5. **General Public** - No special priority

### Veterans' Preference Logic

```
IF Character of Service = "Honorable" THEN
    IF Disability Rating > 0 THEN
        Award 10-Point Preference
    ELSE
        Award 5-Point Preference
ELSE
    No Veterans' Preference
```

### Well-Qualified for CTAP/ICTAP

```
IF Score >= 85 THEN
    "Well-Qualified" = Yes
    CTAP/ICTAP Priority Applies
ELSE
    "Well-Qualified" = No
    Standard Ranking Only
```

## Demo Scenario

The pilot includes sample data demonstrating:

**Position**: HR Specialist (GS-9/11) at CMS
- 5 required competencies
- Keywords: Resume review, federal hiring, veterans' preference
- Minimum: 3 years experience

**Applicant**: John Smith (APP-001)
- 5+ years federal HR experience
- Bachelor's degree in HR Management
- Current HR Specialist at HHS (GS-9)
- 4-year Army veteran with honorable discharge

**Expected Results**:
- Qualification Score: ~80 (Adequately-Qualified)
- Priority Group: VETERANS_5_POINT
- Preference Points: 5
- Status: QUALIFIED

Click "Load Demo Data" in the UI to see this in action.

## Output Reports

### Candidate Report (JSON)
Generated for each applicant:
- Applicant ID and name
- Qualification score and status
- Competency ratings with evidence
- Priority group and preference points
- Falsification risk assessment
- Recommendations for next steps

Example:
```json
{
  "applicant_id": "APP-001",
  "applicant_name": "John Smith",
  "qualification": {
    "overall_score": 82.3,
    "status": "Qualified",
    "strengths": ["Federal HR experience", "Leadership"],
    "gaps": ["Limited supervisory experience"]
  },
  "hiring_priority": {
    "priority_group": "VETERANS_5_POINT",
    "preference_points": 5
  },
  "falsification_risk": {
    "risk_level": "low"
  }
}
```

### Position Summary Report (JSON)
Summary of all candidates for a position:
- Total applicants
- Qualified/Not qualified breakdown
- Top candidates ranked
- Priority group distribution
- High-risk candidates flagged

### CSV Export
Spreadsheet-ready format:
| Rank | Applicant ID | Score | Status | Priority Group | Preference Points |
|------|-------------|-------|--------|----------------|------------------|
| 1 | APP-001 | 82.3 | Qualified | VETERANS_5_POINT | 5 |
| 2 | APP-002 | 75.0 | Qualified | GENERAL | 0 |

## Falsification Detection

The system checks for:
- **Verbatim Copying**: >90% similarity to JOA text
- **Template Language**: Common resume phrases
- **Date Inconsistencies**: Experience vs education timeline
- **Suspicious Patterns**: Hyperbolic language, impossible durations
- **Risk Levels**: Low, Medium, High, Critical

## Compliance

This pilot adheres to:
- **OPM Regulations**: Federal hiring authorities
- **Veterans' Preference Law**: 38 U.S.C. requirements
- **EEO Requirements**: Non-discrimination standards
- **Audit Trail**: All decisions documented with evidence
- **Human Oversight**: AI recommends; humans decide

## Timeline (4–6 Weeks)

| Week | Task | Status |
|------|------|--------|
| 1 | Discovery & Rules Finalization | ✅ Complete |
| 2 | Extraction & Scoring Engine | ✅ Complete |
| 3 | UI & Demo Dashboard | ✅ Complete |
| 4-5 | Refinements & Validation | In Progress |
| 6 | Demo Preparation | Scheduled |

## Next Steps for Production

1. **Integrate Real Grok API**: Set `DEMO_MODE = False` and add API key
2. **USA Staffing Integration**: Connect to bulk applicant import
3. **Database Layer**: Add persistence for audit trail
4. **Notification System**: Email status to applicants
5. **Analytics Dashboard**: Track accuracy and bias metrics
6. **Load Testing**: Validate performance with large batches

## Support & Troubleshooting

**Dashboard Won't Load**:
```bash
pip install streamlit pandas matplotlib seaborn
streamlit run app.py
```

**Evaluation Fails**:
- Check sample files exist in `data/sample_*`
- Verify `config/settings.py` is configured
- Check logs for error messages

**Demo Mode vs Production**:
- `DEMO_MODE = True`: Uses mock responses (fast, free)
- `DEMO_MODE = False`: Requires Grok API key (accurate, production-ready)

## License

Internal Use - CMS HR Innovation Team

## Document References

- [OPM Veterans' Preference Information](https://www.opm.gov/policy-data-oversight/veterans-employment/)
- [SF-50 Form Instructions](https://www.opm.gov/forms/pdf_fill/sf50.pdf)
- [DD-214 Information](https://www.va.gov/records/get-military-records/)
- [SF-15 Veterans' Preference Form](https://www.opm.gov/forms/pdf_fill/sf15.pdf)
- [USA Staffing Help](https://www.usastaffing.us/)

---

**Version**: 0.2.0 (Streamlit UI Added)  
**Last Updated**: December 2024  
**Status**: Active Pilot Phase

## Overview

The Resume Screening Pilot is an AI-powered system designed to automate and streamline federal resume review and qualification assessment processes for CMS and other federal agencies. It leverages large language models (LLM) like Grok to extract, match, and verify applicant qualifications against position requirements while ensuring compliance with federal hiring authorities.

## Key Features

### 1. **Intelligent Document Processing**
- Automatically extracts structured data from:
  - Position descriptions and JOAs (Job Order Announcements)
  - Applicant resumes
  - SF-50 (Notification of Personnel Action)
  - DD-214 (Certificate of Discharge)
  - SF-15 (Veterans' Preference form)
- Converts PDFs and scanned documents to structured data
- Identifies missing required documents

### 2. **Qualification Matching**
- Compares applicant experience against position requirements
- Rates competencies on 1-5 scale with evidence from resumes
- Calculates overall qualification score (0-100)
- Provides detailed justifications for qualification determinations
- Handles edge cases and ambiguous qualifications
- Non-inferential matching (only uses explicit text from resume)

### 3. **Hiring Priority Verification**
- **Veterans' Preference**: Verifies honorable discharge from DD-214; calculates 5 or 10-point preference
- **CTAP (Career Transition Assistance Plan)**: Confirms surplus/displaced status from SF-50
- **ICTAP (Interagency Career Transition Assistance Plan)**: Determines interagency transition eligibility
- Automatically prioritizes candidates according to federal hiring hierarchy
- Generates preference point calculations with audit trail

### 4. **Falsification Detection**
- Detects verbatim copying of JOA text
- Identifies template-generated resumes
- Flags suspicious patterns (excessive hyperbole, inconsistent dates)
- Checks for logical inconsistencies with supporting documents
- Risk levels: Low, Medium, High, Critical
- Automated flagging for hiring manager review

### 5. **Comprehensive Reporting**
- Individual candidate assessment reports with:
  - Qualification scores and status
  - Competency ratings with evidence
  - Hiring priority and preference points
  - Falsification risk assessment
  - Recommendations and next steps
- Position summary report showing:
  - Qualified candidates ranked by score
  - Priority group breakdown
  - High-risk candidates flagged for review
- CSV export for spreadsheet analysis

## Project Structure

```
resume_screening/
├── config/
│   └── settings.py              # Configuration and environment settings
├── src/
│   ├── __init__.py
│   ├── main.py                  # Main CLI orchestrator
│   ├── llm_integration.py        # Grok LLM API client
│   ├── document_processor.py     # Document extraction and processing
│   ├── qualification_matcher.py  # Qualification assessment engine
│   ├── hiring_priority.py        # Hiring priority verification
│   ├── falsification_detector.py # Resume authenticity checking
│   └── reporting.py              # Report generation
├── data/
│   ├── sample_positions/         # Sample JOAs and position descriptions
│   ├── sample_applicants/        # Sample resumes
│   └── sample_documents/         # Sample SF-50, DD-214, etc.
├── output/                       # Generated reports and exports
└── README.md                     # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip or conda for package management

### Setup

1. **Clone or create the repository:**
```bash
cd resume_screening
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

Optional dependencies:
```bash
# For PDF processing
pip install PyPDF2

# For Grok API integration
pip install httpx
```

3. **Configure API Keys (if using real Grok API):**
```bash
export GROK_API_KEY="your-api-key-here"
```

## Configuration

Edit `config/settings.py` to customize:

```python
# Grok API Configuration
GROK_API_KEY = "your-key-here"
GROK_MODEL = "grok-2"

# Screening thresholds
QUALIFICATION_SCORE_THRESHOLD = 70  # Minimum score to qualify
SIMILARITY_THRESHOLD_FALSIFICATION = 90  # Flag if >90% similarity to JOA

# Demo mode (testing without API calls)
DEMO_MODE = True  # Set to False for production
```

## Usage

### 1. **Run Demo Scenario**

The fastest way to see the system in action:

```bash
python -m src.main --demo
```

This runs the complete workflow with sample data:
- Loads sample JOA (HR Specialist position)
- Processes sample applicant resume, SF-50, DD-214
- Generates qualification assessment
- Evaluates hiring priorities
- Detects falsification risks
- Creates detailed reports

### 2. **Screen Applicants for a Specific Position**

```bash
python -m src.main \
  --position-id POS-123 \
  --joa-path path/to/joa.txt \
  --applicants-json path/to/applicants.json
```

**Applicants JSON format:**
```json
[
  {
    "applicant_id": "APP-001",
    "name": "John Smith",
    "resume_path": "path/to/resume.txt",
    "sf50_path": "path/to/sf50.txt",
    "dd214_path": "path/to/dd214.txt"
  }
]
```

### 3. **Programmatic Usage**

```python
from src.main import ResomeScreeningPilot

# Initialize pilot
pilot = ResomeScreeningPilot(demo_mode=False)

# Screen position
results = pilot.screen_position(
    position_id="POS-HR-2024",
    position_joa_path="path/to/joa.txt",
    applicant_data=[
        {
            "applicant_id": "APP-001",
            "name": "John Smith",
            "resume_path": "resume.txt",
            "sf50_path": "sf50.txt",
            "dd214_path": "dd214.txt"
        }
    ]
)

# Access results
print(f"Summary Report: {results['summary_report_path']}")
print(f"CSV Export: {results['csv_export_path']}")
for report in results['candidate_reports']:
    print(f"Candidate Report: {report}")
```

## Workflow Overview

### Step 1: Prepare Position Requirements
- Upload JOA or position description
- LLM extracts: competencies, keywords, minimum qualifications, grade levels
- Output: Structured position profile

### Step 2: Collect Applicant Data
- Upload resume, SF-50, DD-214, optional SF-15
- LLM preprocesses documents, extracts structured data
- Output: Applicant profiles with extracted data

### Step 3: Assess Qualifications
- LLM compares resume against position requirements
- Rates each competency on 1-5 scale with evidence
- Generates overall qualification score (0-100)
- Handles non-inferential matching (explicit text only)

### Step 4: Verify Hiring Priorities
- **Veterans' Preference**: DD-214 character of service → 5-point or 10-point
- **CTAP**: SF-50 surplus/displaced status → prioritize if well-qualified
- **ICTAP**: Interagency transition status → prioritize if well-qualified
- Rank candidates by priority hierarchy

### Step 5: Detect Falsifications
- Scan for >90% similarity to JOA (verbatim copying)
- Identify template language usage
- Flag suspicious patterns and inconsistencies
- Risk assessment: Low, Medium, High, Critical

### Step 6: Generate Reports
- Individual candidate assessment with all findings
- Position summary with rankings and statistics
- CSV export for hiring manager review
- Ready for human sign-off before sending to hiring managers

## Output Files

All reports are saved to `output/` directory:

### Individual Candidate Reports
**File:** `candidate_report_{applicant_id}.json`

```json
{
  "applicant_id": "APP-001",
  "applicant_name": "John Smith",
  "qualification": {
    "overall_score": 82,
    "status": "Qualified",
    "confidence": 0.88,
    "strengths": ["Federal HR experience", "Leadership skills"],
    "gaps": ["Limited supervisory experience"]
  },
  "hiring_priority": {
    "priority_group": "VETERANS_5_POINT",
    "preference_points": 5,
    "veterans_preference": "5-point"
  },
  "falsification_risk": {
    "risk_level": "low",
    "similarity_to_joa": 25
  },
  "overall_recommendation": "RECOMMEND QUALIFICATION as VETERANS_5_POINT: Strong match..."
}
```

### Position Summary Report
**File:** `position_summary_{position_id}.json`

Contains:
- Total applicant count
- Qualified vs not qualified breakdown
- Top 10 candidates ranked by score
- Priority group statistics
- High-risk candidates flagged for review

### CSV Export
**File:** `screening_results_{position_id}.csv`

Spreadsheet-ready format with:
- Applicant ID
- Qualification Score
- Status (Qualified/Not Qualified)
- Priority Group
- Preference Points
- Quick Recommendation

## Key Features in Detail

### Competency-Based Assessment

The system evaluates candidates against specific competencies:

1. **Attention to Detail** - Careful, thorough work; error prevention
2. **Customer Service** - Professional communication; responsiveness
3. **Oral Communication** - Clear verbal communication skills
4. **Problem Solving** - Analytical thinking; logical reasoning
5. **Federal Hiring Knowledge** - Understanding of OPM regulations

Each competency is rated 1-5 based on explicit evidence from resume.

### Veterans' Preference Determination

From DD-214:
- **Character of Service**: Must be "Honorable"
- **Disability Rating**: >0% = 10-point preference; 0% = 5-point preference
- Eligible relatives of disabled veterans = 5-point preference

```
Honorable Discharge + No Disability → 5-point Veteran
Honorable Discharge + Disability → 10-point Veteran
Other Discharge → Not Eligible
```

### CTAP/ICTAP Eligibility

From SF-50:
- **CTAP**: Surplus/Displaced status + must be well-qualified (score ≥80)
- **ICTAP**: Separated within 2 years + must be well-qualified (score ≥80)

### Falsification Detection Examples

The system flags:
- Resume verbatim copying from JOA (>90% similarity)
- Template-generated resumes (common phrases)
- Suspicious hyperbole (expert, genius, revolutionary)
- Date inconsistencies (graduation → work history mismatch)
- Logical gaps (experience exceeds time since graduation)

## Demo Scenario

The demo includes:

**Position:** HR Specialist (GS-9/11) at CMS
- 5 competencies: Attention to Detail, Customer Service, Oral Communication, Problem Solving, Federal Hiring Knowledge
- Keywords: Resume Review, Veterans' Preference, CTAP, ICTAP, Federal Hiring

**Applicant:** John Smith (APP-001)
- 5+ years federal HR experience
- Bachelor's degree in HR Management
- Current position: HR Specialist at HHS
- Veteran with 4 years Army service (Honorable discharge, no disability)
- Expected result: Qualified + Veterans' 5-point preference

## Compliance and Governance

### Legal Compliance
- Follows OPM regulations for federal hiring
- Respects Veterans' Preference law (38 U.S.C.)
- Compliant with Equal Employment Opportunity (EEO) requirements
- Audit-ready with complete decision trails

### Human Oversight
- AI provides recommendations; humans make final decisions
- No automatic rejections—all findings flagged for review
- Falsification risks require human investigation
- Exception handling for edge cases

### Data Security
- DEMO_MODE processes no real data to/from API
- In production: Encrypt all PII uploads
- API calls use secure HTTPS connections
- No long-term storage of personally identifiable information

## Limitations

1. **Non-Inferential Matching**: Only uses explicit text from resume; cannot infer unstated qualifications
2. **Document Quality**: Works best with clear, machine-readable documents
3. **Context Dependency**: Requires accurate JOA/position description input
4. **Human Sign-Off Required**: All hiring decisions require human approval for legal compliance

## Next Steps for Production

1. **API Integration**: Replace demo mode with real Grok API calls
2. **USA Staffing Integration**: Connect to USA Staffing database for bulk processing
3. **Database**: Add persistence layer for applicant and decision tracking
4. **Workflow Automation**: Integrate with email/notification system for applicants
5. **Audit Logging**: Enhanced logging for compliance and auditability
6. **Bias Auditing**: Regular assessment of AI decision patterns for bias
7. **Performance Monitoring**: Track accuracy against manual reviews

## Support and Feedback

For issues, feature requests, or feedback:
- Review generated reports in `output/` directory
- Check logs for error messages and warnings
- Validate input documents are in correct format
- Ensure GROK_API_KEY is set if using production mode

## License

Internal Use - CMS HR Innovation

## Document References

- [OPM Veterans' Preference Information](https://www.opm.gov/policy-data-oversight/veterans-employment/)
- [SF-50 Form Instructions](https://www.opm.gov/forms/pdf_fill/sf50.pdf)
- [DD-214 Information](https://www.va.gov/records/get-military-records/)
- [SF-15 Veterans' Preference Form](https://www.opm.gov/forms/pdf_fill/sf15.pdf)
- [USA Staffing Help](https://www.usastaffing.us/)

---

**Version:** 0.1.0 (Pilot)  
**Last Updated:** December 2024  
**Status:** Active Development
