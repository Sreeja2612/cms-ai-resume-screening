# CMS Resume Screening Pilot - Specification

## Overview

This document defines the scope, functional requirements, acceptance criteria, sample outputs, and demo checklist for the CMS Resume Screening Pilot. It is intended to be a leadership-facing specification for a demo-quality, rules-based resume screening assistant that uses LLMs for extraction and structured evidence generation.

## Objectives

- Demonstrate safe, auditable, and explainable automated assistance for initial resume screening.
- Preserve human-in-the-loop control; AI provides evidence and recommendations, not final decisions.
- Implement CMS-specific rules (CTAP/ICTAP/Veterans preference) and transparent scoring.

## Scope

- Input document types: Position Description (PD/JOA), Resumes (text / PDF), SF-50, DD-214.
- Core capabilities: document ingestion, structured extraction using LLM prompts, rules-based scoring, priority handling, falsification/anomaly detection, per-candidate evidence, CSV/JSON export, Streamlit demo UI.

## Functional Requirements

1. Document Ingestion
   - Accept file uploads via UI and CLI (PDF, TXT). Store only in-memory for demo; do not persist PII.

2. Structured Extraction
   - Use LLM to extract structured fields from PD and resumes using a JSON schema prompt.
   - Validate LLM outputs (basic schema checks, fallback heuristics).

3. Rules-Based Scoring
   - Compute competency scores using weighted competencies defined by CMS rules.
   - Convert competency ratings (1-5) to a 0-100 scale and produce an overall score.

4. Priority Handling
   - Apply CTAP/ICTAP rules and Veterans' Preference (5/10 point) with clear explanations.

5. Falsification / Anomaly Detection
   - Flag potential inconsistencies (date gaps, impossible overlaps, mismatched SSA/unique IDs) and surface evidence.

6. Evidence & Explanation
   - For each candidate, show the extracted structured data, top evidence snippets, and a human-readable scoring explanation.

7. Ranking & Export
   - Rank candidates using CMS priority + adjusted score.
   - Export results as CSV and JSON using a defined schema.

8. Streamlit Demo UI
   - Upload area for PD and multiple resumes.
   - Side-by-side comparison: PD vs Resume summary and evidence view.
   - Per-candidate detail panel with scoring breakdown and export button.

9. Auditing & Logging
   - Record LLM call inputs/outputs to an audit log (demo-mode only). Mask PII when persisted.

10. Testing & Demo Data
   - Include sample PD and sample resumes. Provide deterministic mock LLM responses for acceptance tests.

## Acceptance Criteria (Testable)

- Given a PD and three resumes, the system outputs a CSV with one row per candidate and the following columns: `applicant_id`, `name`, `overall_score`, `qualification_status`, `priority_group`, `preference_points`, `ranking_score`, `evidence_summary`.
- Scoring explanation for each candidate must include: competency breakdown (at least top 2 competencies), overall score, and priority rationale.
- CTAP/ICTAP/Veterans rules applied deterministically when input fields indicate eligibility.
- Side-by-side UI shows PD summary and resume summary with matched evidence snippets for at least top 3 matches.
- CSV export button in UI downloads the expected columns and matches the JSON output.

## CSV Schema (columns)

- `applicant_id` (string)
- `name` (string)
- `overall_score` (float)
- `qualification_status` (string: Well-Qualified/Adequately-Qualified/Not Qualified)
- `priority_group` (string)
- `preference_points` (int)
- `ranking_score` (float)
- `evidence_summary` (string, short rationale / top evidence)
- `source_files` (string, comma-separated uploaded filenames)

## Demo Script / Checklist

1. Launch demo: `run_app.bat` (Windows) or `run_app.sh` (Unix).
2. Upload sample PD from `data/sample_positions/`.
3. Upload multiple resumes from `data/sample_applicants/` (e.g., `john_smith_resume.txt`).
4. Verify extraction results shown for PD and each resume.
5. Review the per-candidate scoring explanation and evidence snippets.
6. Toggle mock-LM mode to validate deterministic outputs for acceptance tests.
7. Export CSV and open to validate schema and data.

## Security & Compliance Notes

- Demo mode must avoid persistent PII storage. If persistence is enabled for testing, ensure data is encrypted and access-limited.
- Audit logs should be limited to metadata or masked values for demos. Maintain explicit opt-in before storing any real PII.

## Implementation Mapping (code -> requirement)

- Document ingestion & extraction: `src/document_processor.py`, `src/llm_integration.py`
- Rules-based scoring and explanations: `src/cms_scoring_rules.py`, `src/qualification_matcher.py`
- Priority logic: `src/hiring_priority.py`, `src/cms_scoring_rules.py`
- Falsification detection: `src/falsification_detector.py`
- Reporting & export: `src/reporting.py`
- Streamlit demo UI and orchestration: `app.py`, `src/main.py`
- Sample data and dummy generator: `data/sample_applicants/`, `tools/generate_dummy_resumes.py`

## Next Steps (recommended)

- Produce a focused gap report mapping current repo behavior to the acceptance criteria (see `cms_gap_report.md`).
- Add unit/integration tests for CSV export, ranking, and CTAP/ICTAP flows.
- Add a dedicated UI panel for side-by-side evidence comparisons if missing.

---

Generated by: GitHub Copilot (GPT-5 mini)
