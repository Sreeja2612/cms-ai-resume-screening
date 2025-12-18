# Dummy Resume Generator

This folder contains `generate_dummy_resumes.py` — a script to create synthetic resumes for testing the CMS AI Resume Screening Pilot.

Quick usage:

```bash
# Create 50 resumes (JSON + TXT + PDF) into data/generated_resumes/
python tools/generate_dummy_resumes.py --count 50 --out data/generated_resumes --formats json txt pdf

# Use a seed for reproducibility and produce 20 resumes with 10% incomplete
python tools/generate_dummy_resumes.py --count 20 --seed 1234 --incomplete_pct 10
```

Notes:
- PDFs require the `fpdf` package. If `fpdf` is not installed, PDF generation will be skipped and a warning will be printed.
- The generator uses `Faker` to create realistic, synthetic content and will never contain real personal data.
- Generated data is suitable for local development and testing only. Do not use these synthetic resumes for production decisions.

Output location:
- Default: `data/generated_resumes/`
- Files will be named like `DUMMY-0001.json`, `DUMMY-0001.txt`, and `DUMMY-0001.pdf` (when PDF enabled).

Customize:
- Edit `tools/generate_dummy_resumes.py` to change titles, skills, companies, degrees, and variety.
