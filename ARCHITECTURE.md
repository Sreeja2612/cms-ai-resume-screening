# CMS AI Resume Screening Pilot - Architecture Guide

## Overview

The CMS AI Resume Screening Pilot is a four-layer system designed to automate federal resume evaluation while maintaining transparency and CMS compliance.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    STREAMLIT WEB UI (app.py)                │
│  - File uploads (PD, resumes, SF-50, DD-214)               │
│  - "Run Evaluation" button                                  │
│  - Ranked results display                                  │
│  - CSV/JSON export                                         │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │    MAIN ORCHESTRATOR    │
        │   (main.py / CLI)       │
        │ Coordinates entire      │
        │ screening process       │
        └────────────┬────────────┘
                     │
         ┌───────────┼───────────┐
         │           │           │
         ▼           ▼           ▼
    ┌────────┐ ┌────────┐ ┌──────────────┐
    │  INPUT │ │EXTRACT │ │   SCORING   │
    │ LAYER  │ │ LAYER  │ │   ENGINE    │
    └────────┘ └────────┘ └──────────────┘


INPUT LAYER
===========
├── Position Description (PD)
│   └─ TXT or PDF file
├── Candidate Resumes
│   └─ Multiple TXT/PDF files
├── SF-50 Forms (Optional)
│   └─ Federal employment status
└── DD-214 Documents (Optional)
    └─ Military service records


EXTRACTION LAYER (document_processor.py)
========================================
Position Extraction:
├── Extract competencies (Attention to Detail, Customer Service, etc.)
├── Extract keywords (resume, screening, federal, etc.)
├── Extract minimum qualifications (experience years, grade level)
└── Extract required documents

Resume Extraction:
├── Extract candidate name and contact
├── Extract work experience (titles, durations, duties)
├── Extract education (degrees, institutions, years)
├── Extract skills and certifications
└── Calculate total years of experience

SF-50 Extraction:
├── Extract agency and position
├── Extract current grade and tenure
├── Extract time-in-grade
├── Identify CTAP/ICTAP status
└── Extract employment status

DD-214 Extraction:
├── Extract service member name
├── Extract service branch and years
├── Extract character of service (Honorable, General, etc.)
├── Extract disability rating
└── Verify veteran status


SCORING ENGINE (cms_scoring_rules.py)
=====================================
Qualification Scoring (0-100):
├── Competency matching (weighted 20-30% each)
│   ├── Attention to Detail (20%)
│   ├── Customer Service (15%)
│   ├── Oral Communication (15%)
│   ├── Problem Solving (20%)
│   └── Federal Hiring Knowledge (30%)
├── Keyword matching (percentage match)
└── Specialized experience validation

Priority Evaluation:
├── CTAP Priority
│   ├── Check: surplus/displaced status (SF-50)
│   └── Check: well-qualified (score ≥ 85)
├── ICTAP Priority
│   ├── Check: separated within window
│   └── Check: well-qualified (score ≥ 85)
├── Veterans' Preference
│   ├── Check: Honorable discharge (DD-214)
│   ├── Apply: 10-point (if disabled)
│   └── Apply: 5-point (if non-disabled)
└── General Public (no priority)

Well-Qualified Determination:
├── Score ≥ 85 = Well-Qualified
├── Score 70-84 = Adequately-Qualified
└── Score < 70 = Not Qualified

Ranking Calculation:
├── Primary: Priority group (CTAP > ICTAP > Veterans > General)
├── Secondary: Qualification score
└── Tertiary: Preference points


OUTPUT LAYER (reporting.py + app.py)
====================================
Individual Candidate Report:
├── Applicant ID and name
├── Qualification score and status
├── Competency ratings with evidence
├── Priority group and preference points
├── Falsification risk assessment
└── Recommendation for next steps

Position Summary Report:
├── Total applicant count
├── Qualified/Not qualified breakdown
├── Top candidates (ranked by score)
├── Priority group distribution
├── High-risk candidates flagged
└── Average score and statistics

Streamlit Dashboard:
├── File upload interface
├── Evaluation results table
├── Individual candidate details
├── Competency heatmaps
├── Priority breakdown
├── Falsification risk display
└── CSV/JSON export buttons


DATA FLOW
=========

1. USER UPLOADS DOCUMENTS
   PD + Resumes + SF-50/DD-214
              ↓
2. STREAMLIT APP (app.py)
   Saves files temporarily
              ↓
3. MAIN ORCHESTRATOR (main.py)
   - Initializes components
   - Coordinates workflow
              ↓
4. DOCUMENT PROCESSOR (document_processor.py)
   - Loads documents
   - Calls LLM to extract data
   - Returns structured data
              ↓
5. QUALIFICATION MATCHER (qualification_matcher.py)
   - Compares resume vs position requirements
   - Scores each competency 1-5
   - Calculates overall score 0-100
              ↓
6. HIRING PRIORITY EVALUATOR (hiring_priority.py)
   - Verifies CTAP/ICTAP/Veterans status
   - Determines priority group
   - Calculates preference points
              ↓
7. FALSIFICATION DETECTOR (falsification_detector.py)
   - Checks for JOA verbatim copying
   - Detects template language
   - Flags suspicious patterns
              ↓
8. CMS SCORING ENGINE (cms_scoring_rules.py)
   - Applies weighted competency scoring
   - Determines well-qualified status
   - Calculates ranking score
   - Generates explanation text
              ↓
9. REPORTING ENGINE (reporting.py)
   - Combines all assessments
   - Generates candidate reports
   - Creates summary report
   - Formats for export
              ↓
10. STREAMLIT UI (app.py)
    - Displays ranked candidates
    - Shows competency heatmaps
    - Provides detail tabs
    - Enables CSV/JSON export


KEY CLASSES AND MODULES
=======================

llm_integration.py
├── GrokLLMClient - Grok API communication
├── LLMResponse - Structured LLM output
└── create_llm_client() - Factory

document_processor.py
├── DocumentProcessor - Document loading and extraction
├── ApplicantProfile - Complete applicant data
├── PositionProfile - Complete position data
├── Document - Individual document representation
└── create_document_processor() - Factory

qualification_matcher.py
├── QualificationMatcher - Qualification assessment
├── QualificationAssessment - Individual assessment result
├── QualificationStatus - Enum (Qualified, Not Qualified, etc)
└── create_qualification_matcher() - Factory

hiring_priority.py
├── HiringPriorityEvaluator - Priority evaluation
├── HiringPriority - Priority assessment result
├── PriorityGroup - Enum (CTAP, ICTAP, VETERANS, GENERAL)
├── VeteransPreference - Veterans' preference details
└── create_hiring_priority_evaluator() - Factory

falsification_detector.py
├── FalsificationDetector - Authenticity checking
├── FalsificationRisk - Risk assessment result
├── RiskLevel - Enum (Low, Medium, High, Critical)
└── create_falsification_detector() - Factory

cms_scoring_rules.py
├── CMSScoringEngine - Rules-based scoring
├── CMSScoringRules - CMS rules configuration
├── WellQualifiedStatus - Enum (Well-Qualified, etc)
└── create_scoring_engine() - Factory

reporting.py
├── ReportGenerator - Report creation
├── save_candidate_report() - JSON report
├── save_position_summary_report() - Summary
└── export_to_csv() - CSV export

main.py
├── ResomeScreeningPilot - Main orchestrator
├── screen_position() - Run complete screening
└── run_demo_scenario() - Demo with sample data

app.py
├── Streamlit UI - Web dashboard
├── File upload section
├── Results display
├── Export buttons
└── Demo data loader


CONFIGURATION (config/settings.py)
==================================
GROK_API_KEY - Grok LLM API key
GROK_MODEL - Model name ("grok-2")
DEMO_MODE - True for mock responses, False for real API
QUALIFICATION_SCORE_THRESHOLD - Minimum score to qualify
SIMILARITY_THRESHOLD_FALSIFICATION - JOA similarity threshold


SAMPLE DATA INCLUDED
====================
data/sample_positions/
└── hr_specialist_joa.txt - Sample position description

data/sample_applicants/
└── john_smith_resume.txt - Sample resume

data/sample_documents/
├── john_smith_sf50.txt - Sample SF-50
└── john_smith_dd214.txt - Sample DD-214


EXTENSIONS FOR PRODUCTION
==========================

USA Staffing Integration:
├── Connect to USA Staffing API
├── Bulk import applicants
├── Automated status updates
└── Webhook callbacks

Database Layer:
├── Store applicant data
├── Store assessment results
├── Track hiring decisions
├── Maintain audit log
└── Support for analytics

Notification System:
├── Email applicants status
├── Notify hiring managers
├── Alert on flagged resumes
└── Ranking updates

Enhanced Analytics:
├── Bias detection/auditing
├── Performance metrics
├── Accuracy tracking
├── Cost analysis
└── Decision explanations

API Layer:
├── RESTful API endpoints
├── Batch screening endpoint
├── Decision logging
└── Report retrieval


DEMO MODE vs PRODUCTION
=======================

DEMO MODE (DEMO_MODE = True):
├── Uses mock LLM responses
├── No API costs
├── Fast testing
├── Sample data included
└── Perfect for pilot demos

PRODUCTION MODE (DEMO_MODE = False):
├── Uses real Grok API
├── Requires API key
├── Higher accuracy
├── Handles PDFs natively
└── Suitable for deployment
