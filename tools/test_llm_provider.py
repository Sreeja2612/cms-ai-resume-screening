"""Simple smoke-test for LLM provider wiring.

This script imports `create_llm_client` with `demo_mode=True` and runs a
couple of extraction calls to verify the client interface and mocked outputs.

Run:
    python tools\test_llm_provider.py

"""
import json
import sys
import os
from pathlib import Path

# Ensure project root is on sys.path so `src` package imports work when running
# this script directly (python tools\test_llm_provider.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.llm_integration import create_llm_client


def pretty_print(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main():
    client = create_llm_client(demo_mode=True)

    print("LLM Client:", type(client).__name__)

    pos_text = (
        "This HR Specialist position requires 3+ years of federal HR experience, "
        "strong communication skills, and attention to detail. Applicants must submit a resume and SF-50."
    )

    resume_text = (
        "John Smith\nExperienced HR Specialist with 5 years of federal HR experience. "
        "Performed resume review, recruitment, and qualification assessments."
    )

    print("\n-- Extract Position Requirements --")
    resp = client.extract_position_requirements(pos_text)
    pretty_print(resp.parsed_data or resp.raw_text)

    print("\n-- Extract Resume Content --")
    resp = client.extract_resume_content(resume_text)
    pretty_print(resp.parsed_data or resp.raw_text)

    print("\n-- Match Resume to Requirements --")
    # Use simple parsed dicts if demo responses returned parsed_data
    resume_data = resp.parsed_data if resp.parsed_data else {"candidate_name": "John Smith"}
    reqs = {"competencies": [{"name": "Attention to Detail"}], "keywords": ["federal", "HR"]}
    match_resp = client.match_resume_to_requirements(resume_data, reqs, pos_text)
    pretty_print(match_resp.parsed_data or match_resp.raw_text)


if __name__ == "__main__":
    main()
