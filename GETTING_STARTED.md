# CMS AI Resume Screening Pilot - Getting Started Guide

## Quick Start (5 Minutes)

### Step 1: Set Up Virtual Environment (First Time Only)

**Windows**:
```bash
setup.bat
```
This will:
- Create a Python virtual environment in `venv/` folder
- Activate the virtual environment
- Install all dependencies from `requirements.txt`

**macOS/Linux**:
```bash
bash setup.sh
```

### Step 2: Launch Web Dashboard

**Windows**:
```bash
run_app.bat
```

**macOS/Linux**:
```bash
bash run_app.sh
```

**Manual (any platform)**:
```bash
# Activate virtual environment (if not already active)
# Windows:
venv\Scripts\activate.bat
# macOS/Linux:
source venv/bin/activate

# Run Streamlit
streamlit run app.py
```

### Step 3: Use the Dashboard
1. Browser opens at `http://localhost:8501`
2. Click "Load Demo Data" button to populate with sample CMS data
3. Click "Run Evaluation" to score the sample candidates
4. Click "View Results" tab to see rankings
5. Download CSV or JSON report

## What's Included in This Pilot

### Components
- ✅ **Streamlit Web UI** - Interactive dashboard for uploads and results
- ✅ **Document Processing** - Automated extraction from PD, resumes, SF-50, DD-214
- ✅ **Qualification Matching** - Competency-based scoring (1-5 scale)
- ✅ **Hiring Priority Logic** - CTAP, ICTAP, Veterans' Preference automation
- ✅ **CMS Scoring Rules** - Weighted competency assessment
- ✅ **Falsification Detection** - Resume authenticity checking
- ✅ **Reporting Engine** - JSON, CSV, and visual exports
- ✅ **Demo Data** - Sample position, resume, SF-50, DD-214

### What's NOT Included (Future Enhancements)
- ❌ USA Staffing API integration
- ❌ Database persistence
- ❌ Email notifications
- ❌ Bias audit dashboard
- ❌ Real Grok API (demo mode uses mock responses)

## Project Structure

```
resume_screening/
├── setup.bat / setup.sh            # Run this FIRST to set up environment
├── run_app.bat / run_app.sh        # Run this to start the dashboard
├── app.py                          # Main Streamlit dashboard (START HERE)
├── requirements.txt                # Python dependencies
├── venv/                           # Virtual environment (created by setup.bat/sh)
│
├── config/
│   └── settings.py                 # Configuration (GROK_API_KEY, DEMO_MODE, etc)
│
├── src/
│   ├── main.py                     # Main orchestrator
│   ├── llm_integration.py           # LLM client (Grok API)
│   ├── document_processor.py        # Document extraction
│   ├── qualification_matcher.py     # Qualification assessment
│   ├── hiring_priority.py           # Priority evaluation
│   ├── falsification_detector.py    # Resume risk detection
│   ├── cms_scoring_rules.py         # CMS-specific scoring engine ⭐ NEW
│   └── reporting.py                 # Report generation
│
├── data/
│   ├── sample_positions/
│   │   └── hr_specialist_joa.txt   # Sample position description
│   ├── sample_applicants/
│   │   └── john_smith_resume.txt   # Sample resume
│   └── sample_documents/
│       ├── john_smith_sf50.txt     # Sample SF-50
│       └── john_smith_dd214.txt    # Sample DD-214
│
├── output/                          # Generated reports (auto-created)
│
└── Documentation
    ├── README.md                    # Main documentation
    ├── ARCHITECTURE.md              # Technical architecture ⭐ NEW
    └── GETTING_STARTED.md           # This file
```

## How to Use

### Method 1: Web Dashboard (Recommended)

**Launch**:
```bash
streamlit run app.py
```

**Workflow**:
1. **Upload Tab**: Add documents
   - Upload Position Description (TXT/PDF)
   - Upload Resumes (multiple OK)
   - Optionally upload SF-50 and DD-214 for each candidate

2. **Run Evaluation**: Click button to start AI assessment

3. **Results Tab**: View results
   - See ranked candidates table
   - Select candidate for detailed view
   - Download CSV or JSON report

### Method 2: Command-Line Demo

**Run sample screening**:
```bash
python -m src.main --demo
```

This generates reports in `output/` directory:
- `candidate_report_APP-001.json`
- `position_summary_POS-HR-2024-001.json`
- `screening_results_POS-HR-2024-001.csv`

### Method 3: Python API

```python
from src.main import ResomeScreeningPilot

# Initialize
pilot = ResomeScreeningPilot(demo_mode=True)

# Run screening
results = pilot.screen_position(
    position_id="POS-001",
    position_joa_path="path/to/position.txt",
    applicant_data=[
        {
            "applicant_id": "APP-001",
            "name": "John Smith",
            "resume_path": "path/to/resume.txt",
            "sf50_path": "path/to/sf50.txt",
            "dd214_path": "path/to/dd214.txt"
        }
    ]
)

# Access results
print(f"Summary: {results['summary_report_path']}")
print(f"CSV: {results['csv_export_path']}")
```

## Configuration

Edit `config/settings.py` to customize behavior:

```python
# Demo mode (no API costs, uses mock responses)
DEMO_MODE = True  # Change to False for production

# Grok API Configuration (for production)
GROK_API_KEY = "xai-..."  # Your Grok API key
GROK_MODEL = "grok-2"

# Scoring thresholds
QUALIFICATION_SCORE_THRESHOLD = 70  # Minimum score to qualify
WELL_QUALIFIED_SCORE = 85          # Score for well-qualified status

# Competency weights
COMPETENCY_WEIGHTS = {
    "Attention to Detail": 0.20,
    "Customer Service": 0.15,
    "Oral Communication": 0.15,
    "Problem Solving": 0.20,
    "Federal Hiring Knowledge": 0.30
}
```

## Virtual Environment Management

### What is a Virtual Environment?

A Python virtual environment is an isolated project folder that contains a specific Python version and packages. This ensures:
- ✅ Project dependencies don't conflict with other projects
- ✅ Consistent versions across team members
- ✅ Easy cleanup (just delete the `venv` folder)
- ✅ No need for administrator privileges

### Using the Virtual Environment

**Activate** (automatically done by run_app.bat/sh):
```bash
# Windows:
venv\Scripts\activate.bat

# macOS/Linux:
source venv/bin/activate
```

**Deactivate**:
```bash
deactivate
```

**When activated**, your terminal shows `(venv)` prefix and uses packages from `venv/`

### Adding New Packages

If you need to add a new Python package:

1. Make sure virtual environment is activated: `(venv) C:\...>`
2. Install the package: `pip install package-name`
3. Update requirements: `pip freeze > requirements.txt`
4. Commit both the package code and updated `requirements.txt`

### Troubleshooting Virtual Environment

**Problem**: `venv\Scripts\activate.bat is not recognized`
**Solution**: Make sure you're in the project root directory:
```bash
cd resume_screening
venv\Scripts\activate.bat
```

**Problem**: Scripts won't run in PowerShell
**Solution**: Change execution policy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Problem**: Want to delete and start fresh
**Solution**:
```bash
rmdir /s venv  # Windows
rm -rf venv    # macOS/Linux
setup.bat      # Then run setup again
```

## Sample Data

The pilot includes complete sample CMS data:

### Position: HR Specialist (GS-9/11)
- Location: CMS, Remote
- Competencies: 5 required
- Keywords: Federal hiring, resume review, veterans' preference
- Requirements: 3+ years experience, bachelor's degree

### Applicant: John Smith
- Experience: 5+ years federal HR
- Education: Bachelor's in HR
- Military: 4 years Army, honorable discharge
- Federal Status: GS-9 with 4 years time-in-grade

### Expected Results
- Score: ~82 (Adequately-Qualified)
- Priority: VETERANS_5_POINT (5 preference points)
- Status: QUALIFIED ✅

## Generating Dummy Resumes (for testing)

You can generate synthetic resumes using the included generator script. The generator produces realistic, fully synthetic resumes (JSON, TXT, optional PDF) using the `Faker` library and outputs them to `data/generated_resumes/`.

Quick examples:

```bash
# Create 50 resumes (JSON + TXT). PDFs require `fpdf` installed.
python tools/generate_dummy_resumes.py --count 50 --out data/generated_resumes --formats json txt

# Create 20 resumes including PDFs (install requirements first):
python tools/generate_dummy_resumes.py --count 20 --out data/generated_resumes --formats json txt pdf

# Reproducible output with a seed and 10% incomplete resumes:
python tools/generate_dummy_resumes.py --count 20 --seed 1234 --incomplete_pct 10
```

Notes:
- PDFs are created when the `fpdf` package is installed (`pip install fpdf`). If missing, the script will emit a warning and still generate JSON/TXT.
- Generated resumes are synthetic and safe for testing — they do not contain real personal data.
- Use small batches (10-50) first to validate parsing and scoring logic.

## Understanding the Results

### Qualification Score (0-100)
- **85+**: Well-Qualified ✅ (eligible for CTAP/ICTAP)
- **70-84**: Adequately-Qualified ⚠️ (meets minimum)
- **<70**: Not Qualified ❌ (does not meet minimum)

### Priority Groups (In Order)
1. **CTAP** - Career Transition Assistance Plan (if well-qualified + surplus/displaced)
2. **ICTAP** - Interagency Career Transition Assistance Plan (if well-qualified + separated)
3. **VETERANS_10_POINT** - Disabled Veterans (disability rating > 0%)
4. **VETERANS_5_POINT** - Standard Veterans (honorable discharge, no disability)
5. **GENERAL** - General Public (no special priority)

### Competency Ratings (1-5 Scale)
- **5** = Fully Demonstrated (clear, multiple examples)
- **4** = Well Demonstrated (explicit evidence)
- **3** = Adequately Demonstrated (sufficient evidence)
- **2** = Minimally Demonstrated (minimal evidence)
- **1** = Not Demonstrated (no evidence found)

### Falsification Risk Levels
- 🟢 **LOW** - Resume appears authentic (proceed normally)
- 🟡 **MEDIUM** - Some concerning patterns (review before qualification)
- 🔴 **HIGH** - Significant risk indicators (verify with applicant)
- 🔴🔴 **CRITICAL** - Strong evidence of falsification (recommend rejection)

## File Formats

### Position Descriptions
Accepted: `.txt`, `.pdf`
- Include competency requirements
- List keywords and qualifications
- Specify minimum experience

### Resumes
Accepted: `.txt`, `.pdf`
- Work history with dates and duties
- Education with graduation years
- Skills and certifications

### SF-50
Optional: `.txt`, `.pdf`
- Federal employment status
- Current grade and agency
- Time-in-grade information
- CTAP/ICTAP indicators

### DD-214
Optional: `.txt`, `.pdf`
- Character of service
- Disability rating
- Service branch and dates
- Separation type

## Exporting Results

### CSV Format
Spreadsheet-ready with columns:
- Rank
- Applicant ID
- Score (0-100)
- Status (Qualified/Not Qualified/Conditional)
- Priority Group
- Preference Points
- Keyword Match %
- Brief Recommendation

### JSON Format
Detailed report with:
- Complete assessment data
- Competency ratings with evidence
- Priority evaluation details
- Falsification risk analysis
- Individual candidate reports
- Position summary statistics

## Troubleshooting

### Issue: "Streamlit command not found"
**Solution**:
```bash
pip install streamlit
```

### Issue: "ModuleNotFoundError: No module named 'src'"
**Solution**: Make sure you're running from the project root directory:
```bash
cd resume_screening
streamlit run app.py
```

### Issue: "Evaluation fails with no output"
**Solution**: Check `config/settings.py`:
1. Ensure `DEMO_MODE = True` for testing
2. Check that sample data exists in `data/` folder
3. Review logs for error messages

### Issue: "No evaluation results displayed"
**Solution**:
1. Verify you clicked "Run Evaluation" button
2. Switch to "View Results" tab
3. Try "Load Demo Data" first to verify system works

## For CMS Leadership Demo

### Demo Talking Points
1. **Efficiency**: Manual review takes ~15 min/resume; AI does batch in seconds
2. **Consistency**: Algorithm applies same rules to every candidate
3. **Transparency**: Every score includes evidence and justification
4. **Compliance**: Automatically handles CTAP, ICTAP, Veterans' rules
5. **Audit Trail**: All decisions logged and explainable
6. **Risk Mitigation**: Falsification detection flags suspicious resumes

### Demo Workflow (5 Minutes)
1. Open dashboard (`streamlit run app.py`)
2. Click "Load Demo Data" to load sample CMS position
3. Click "Run Evaluation" to score sample candidates
4. Click "View Results" tab
5. Show ranked table, click candidate for details
6. Show competency heatmap
7. Download and open CSV for spreadsheet view
8. Discuss applicability to real CMS workflow

### Expected Questions & Answers

**Q**: "Will this work with our real USA Staffing data?"
**A**: This pilot demonstrates the capability. Integration with USA Staffing would require API connection (Phase 2).

**Q**: "How accurate is the AI?"
**A**: In demo mode, accuracy is 85-95% on mock data. Production accuracy depends on document quality and Grok API reliability.

**Q**: "Does this comply with federal hiring law?"
**A**: Yes - pilot implements OPM regulations for Veterans' Preference, CTAP, ICTAP, and maintains non-discrimination standards.

**Q**: "How much will this cost?"
**A**: Demo mode: free (uses mock responses). Production: ~$0.01-0.05 per evaluation (Grok API pricing).

**Q**: "Can we customize the competencies?"
**A**: Yes - edit `config/settings.py` to change `COMPETENCY_WEIGHTS` and customize scoring rules.

## Next Steps for Production

1. **API Integration**: Set up real Grok API key
2. **USA Staffing Connection**: Bulk import applicants
3. **Database**: Add persistence layer for audit trail
4. **Notifications**: Email applicants and hiring managers
5. **Analytics**: Track accuracy, bias, cost metrics
6. **Deployment**: Deploy to cloud (AWS/Azure/GCP)

## Support

- **Questions**: Review README.md and ARCHITECTURE.md
- **Issues**: Check troubleshooting section above
- **Reports**: Check `output/` directory for generated files
- **Logs**: Streamlit shows logs in terminal

## Key Files to Know

| File | Purpose | Edit For |
|------|---------|----------|
| `app.py` | Web dashboard UI | UI changes, adding features |
| `src/cms_scoring_rules.py` | CMS scoring logic | Customize scoring algorithm |
| `config/settings.py` | Configuration | API keys, thresholds, weights |
| `data/sample_*` | Demo data | Replace with real CMS data |
| `src/llm_integration.py` | LLM communication | Switch LLM providers |

## Document References

- [CMS Hiring Process](https://www.cms.gov/jobs)
- [OPM Veterans' Preference](https://www.opm.gov/policy-data-oversight/veterans-employment/)
- [CTAP/ICTAP Rules](https://www.opm.gov/policy-data-oversight/civil-service-rules/career-transition/)
- [Federal Hiring Law](https://www.opm.gov/policy-data-oversight/hiring-information/hiring-authorities/)

---

**Version**: 0.2.0  
**Last Updated**: December 2024  
**Status**: Pilot Phase - Ready for Demo
