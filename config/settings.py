"""
Configuration settings for Resume Screening Pilot
"""
import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
SAMPLE_POSITIONS_DIR = DATA_DIR / "sample_positions"
SAMPLE_APPLICANTS_DIR = DATA_DIR / "sample_applicants"
SAMPLE_DOCUMENTS_DIR = DATA_DIR / "sample_documents"

# Grok API Configuration
GROK_API_KEY = os.getenv("GROK_API_KEY", "ae1e1841-4326-4b36-a8a9-8a1a7237db11")
GROK_MODEL = "grok-2"
GROK_API_BASE = "https://api.x.ai/v1"

# LLM Provider selection (GROQ for temporary, GROK for future)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "GROQ")  # Options: GROQ | GROK

# Groq API Configuration (temporary)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
GROQ_API_BASE = os.getenv("GROQ_API_BASE", "https://api.groq.ai/v1")

# Screening Configuration
QUALIFICATION_SCORE_THRESHOLD = 70  # Minimum score to qualify
SIMILARITY_THRESHOLD_FALSIFICATION = 90  # Flag if >90% similarity to templates
CONFIDENCE_REQUIRED_FOR_DISQUALIFICATION = 0.85

# Hiring Priorities
HIRING_PRIORITY_ORDER = ["CTAP", "ICTAP", "VETERANS_10_POINT", "VETERANS_5_POINT", "GENERAL"]

# Veterans' Preference Points
VETERANS_POINTS = {
    "disabled_veteran": 10,
    "standard_veteran": 5,
    "eligible_relative": 5
}

# Competency Rating Scale
RATING_SCALE = {
    1: "Not Demonstrated",
    2: "Minimally Demonstrated",
    3: "Adequately Demonstrated",
    4: "Well Demonstrated",
    5: "Fully Demonstrated"
}

# Document Types Expected
REQUIRED_DOCUMENTS = {
    "resume": "Applicant resume/CV",
    "sf50": "SF-50 (Notification of Personnel Action)",
    "dd214": "DD-214 (Certificate of Release or Discharge from Active Duty)",
}

OPTIONAL_DOCUMENTS = {
    "sf15": "SF-15 (Application for 10-Point Veteran Preference)",
    "questionnaire": "USA Jobs Questionnaire Responses"
}

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Testing/Demo Mode
DEMO_MODE = True  # Set to True for testing without actual Grok API calls
DEMO_RESPONSE_DELAY = 0.5  # Seconds to simulate API response time
