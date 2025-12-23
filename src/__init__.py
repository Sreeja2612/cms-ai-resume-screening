"""
Resume Screening Pilot - AI-Integrated Federal Hiring System
"""

__version__ = "0.1.0"
__author__ = "CMS HR Innovation Team"

from .llm_integration import create_llm_client, GrokLLMClient, GroqLLMClient, LLMResponse
from .document_processor import (
    create_document_processor, DocumentProcessor, DocumentType,
    ApplicantProfile, PositionProfile, Document
)
from .qualification_matcher import (
    create_qualification_matcher, QualificationMatcher,
    QualificationAssessment, QualificationStatus
)
from .hiring_priority import (
    create_hiring_priority_evaluator, HiringPriorityEvaluator,
    HiringPriority, PriorityGroup, VeteransPreference
)
from .falsification_detector import (
    create_falsification_detector, FalsificationDetector,
    FalsificationRisk, RiskLevel
)
from .reporting import create_report_generator, ReportGenerator

__all__ = [
    "create_llm_client",
    "GrokLLMClient",
    "GroqLLMClient",
    "LLMResponse",
    "create_document_processor",
    "DocumentProcessor",
    "DocumentType",
    "ApplicantProfile",
    "PositionProfile",
    "Document",
    "create_qualification_matcher",
    "QualificationMatcher",
    "QualificationAssessment",
    "QualificationStatus",
    "create_hiring_priority_evaluator",
    "HiringPriorityEvaluator",
    "HiringPriority",
    "PriorityGroup",
    "VeteransPreference",
    "create_falsification_detector",
    "FalsificationDetector",
    "FalsificationRisk",
    "RiskLevel",
    "create_report_generator",
    "ReportGenerator",
]
