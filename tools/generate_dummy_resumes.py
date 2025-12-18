#!/usr/bin/env python3
"""
Generate synthetic dummy resumes for testing the CMS AI Resume Screening Pilot.
Outputs JSON, plain text, and simple PDF resumes into `data/generated_resumes/`.

Usage:
    python tools/generate_dummy_resumes.py --count 20 --out data/generated_resumes --formats json txt pdf

Options:
    --count N         Number of resumes to generate (default 10)
    --out PATH        Output directory (default: data/generated_resumes)
    --formats         Space-separated list of formats: json txt pdf (default: json txt)
    --seed            Random seed for reproducibility
    --incomplete_pct  Percent of resumes to purposely make incomplete (0-100)

This script uses Faker and fpdf. Add them to your environment with:
    pip install Faker fpdf

"""
import argparse
import json
import os
import random
from datetime import datetime
from pathlib import Path

from faker import Faker

try:
    from fpdf import FPDF
    PDF_AVAILABLE = True
except Exception:
    PDF_AVAILABLE = False


fake = Faker()

JOB_TITLES = [
    "HR Specialist",
    "Human Resources Generalist",
    "Recruitment Coordinator",
    "Benefits Analyst",
    "Personnel Assistant",
    "HR Advisor",
    "Talent Acquisition Specialist",
]

DEGREES = [
    "Bachelor of Science in Human Resources",
    "Bachelor of Arts in Psychology",
    "Master of Public Administration",
    "Associate Degree in Business Administration",
    "Bachelor of Science in Management",
]

SKILLS = [
    "Employee Relations",
    "Recruitment",
    "HRIS",
    "Benefits Administration",
    "Performance Management",
    "MS Office",
    "Data Analysis",
    "Applicant Tracking Systems",
    "Conflict Resolution",
]

COMPANIES = [
    "Department of Health and Human Services",
    "Centers for Medicare & Medicaid Services",
    "State Health Agency",
    "Private HR Consulting LLC",
    "Federal Staffing Solutions",
]


def generate_experience(num_entries: int = 3, start_year_min=2005):
    experiences = []
    current_year = datetime.now().year
    for i in range(num_entries):
        title = random.choice(JOB_TITLES)
        company = random.choice(COMPANIES)
        end_year = random.randint(start_year_min + i, current_year)
        start_year = random.randint(max(start_year_min, end_year - random.randint(1, 6)), end_year - 0)
        bullets = [fake.sentence(nb_words=8) for _ in range(random.randint(2, 5))]
        experiences.append(
            {
                "title": title,
                "company": company,
                "start_year": start_year,
                "end_year": end_year,
                "bullets": bullets,
            }
        )
    return experiences


def generate_resume(index: int, incomplete_pct: int = 0):
    profile = fake.simple_profile()
    name = profile.get("name")
    email = profile.get("mail")
    phone = fake.phone_number()
    address = fake.address().replace("\n", ", ")
    summary = fake.paragraph(nb_sentences=3)

    num_exp = random.randint(1, 5)
    experiences = generate_experience(num_exp)

    education = [
        {
            "degree": random.choice(DEGREES),
            "institution": fake.company() + " University",
            "year": random.randint(2000, 2022),
        }
    ]

    skills = random.sample(SKILLS, k=random.randint(3, 6))

    # Build structure
    resume = {
        "id": f"DUMMY-{index:04d}",
        "name": name,
        "email": email,
        "phone": phone,
        "address": address,
        "summary": summary,
        "experiences": experiences,
        "education": education,
        "skills": skills,
        "veteran_status": random.choice(["None", "Veteran", "Veteran-Disabled"]),
    }

    # Introduce incomplete resumes
    if incomplete_pct > 0 and random.randint(1, 100) <= incomplete_pct:
        # Remove either summary, education, or skills randomly
        choice = random.choice(["summary", "education", "skills", "experiences"])
        resume.pop(choice, None)
        resume["_incomplete_flag"] = choice

    return resume


def resume_to_text(resume: dict) -> str:
    lines = []
    lines.append(resume.get("name", ""))
    lines.append(resume.get("email", "") + " | " + resume.get("phone", ""))
    lines.append(resume.get("address", ""))
    lines.append("\nSUMMARY:\n" + resume.get("summary", ""))
    lines.append("\nEXPERIENCE:")
    for e in resume.get("experiences", []):
        lines.append(f"- {e['title']} at {e['company']} ({e['start_year']} - {e['end_year']})")
        for b in e.get("bullets", []):
            lines.append(f"    • {b}")
    lines.append("\nEDUCATION:")
    for ed in resume.get("education", []):
        lines.append(f"- {ed['degree']}, {ed['institution']} ({ed['year']})")
    lines.append("\nSKILLS: " + ", ".join(resume.get("skills", [])))
    return "\n".join(lines)


def resume_to_pdf_text(resume: dict, pdf_path: Path):
    if not PDF_AVAILABLE:
        raise RuntimeError("PDF generation requires `fpdf` package. Install with: pip install fpdf")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, txt=resume.get("name", ""), ln=True)
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, txt=f"{resume.get('email','')} | {resume.get('phone','')}", ln=True)
    pdf.cell(0, 6, txt=resume.get("address", ""), ln=True)
    pdf.ln(4)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 6, txt="Summary", ln=True)
    pdf.set_font("Arial", size=10)
    pdf.multi_cell(0, 6, resume.get("summary", ""))
    pdf.ln(2)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 6, txt="Experience", ln=True)
    pdf.set_font("Arial", size=10)
    for e in resume.get("experiences", []):
        pdf.cell(0, 6, txt=f"{e['title']} at {e['company']} ({e['start_year']} - {e['end_year']})", ln=True)
        for b in e.get("bullets", []):
            pdf.multi_cell(0, 6, f"  - {b}")
    pdf.ln(2)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 6, txt="Education", ln=True)
    pdf.set_font("Arial", size=10)
    for ed in resume.get("education", []):
        pdf.cell(0, 6, txt=f"{ed['degree']}, {ed['institution']} ({ed['year']})", ln=True)
    pdf.ln(2)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 6, txt="Skills", ln=True)
    pdf.set_font("Arial", size=10)
    pdf.multi_cell(0, 6, ", ".join(resume.get("skills", [])))

    pdf.output(str(pdf_path))


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic dummy resumes for testing")
    parser.add_argument("--count", type=int, default=10, help="Number of resumes to generate")
    parser.add_argument("--out", type=str, default="data/generated_resumes", help="Output directory")
    parser.add_argument("--formats", nargs="+", default=["json", "txt"], help="Formats to output: json txt pdf")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    parser.add_argument("--incomplete_pct", type=int, default=5, help="Percent of resumes to make incomplete (0-100)")

    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
        Faker.seed(args.seed)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    formats = [f.lower() for f in args.formats]
    if "pdf" in formats and not PDF_AVAILABLE:
        print("Warning: PDF format requested but `fpdf` not installed. PDFs will not be created.")

    for i in range(1, args.count + 1):
        res = generate_resume(i, incomplete_pct=args.incomplete_pct)
        base = out_dir / res["id"]
        # JSON
        if "json" in formats:
            with open(base.with_suffix(".json"), "w", encoding="utf-8") as fh:
                json.dump(res, fh, indent=2, ensure_ascii=False)
        # TXT
        if "txt" in formats:
            txt = resume_to_text(res)
            with open(base.with_suffix(".txt"), "w", encoding="utf-8") as fh:
                fh.write(txt)
        # PDF
        if "pdf" in formats and PDF_AVAILABLE:
            try:
                resume_to_pdf_text(res, base.with_suffix(".pdf"))
            except Exception as e:
                print(f"Failed to generate PDF for {res['id']}: {e}")

    print(f"Generated {args.count} resumes in: {out_dir}")


if __name__ == "__main__":
    main()
