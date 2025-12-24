"""LLM Integration Module - Supports multiple LLM providers (GROQ, GROK).
This module provides provider-specific clients with a common interface and
a factory `create_llm_client` that returns the configured provider.
"""

import json
import logging
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass
import re

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    """Structured response from LLM"""
    raw_text: str
    parsed_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    confidence: float = 1.0


class GrokLLMClient:
    """Client for Grok LLM API - handles all LLM interactions.
    Kept for future use when switching to GROK. Works similarly to GroqLLMClient.
    """

    def __init__(self, api_key: str, model: str = "grok-2", demo_mode: bool = False, api_base: str = "https://api.x.ai/v1"):
        self.api_key = api_key
        self.model = model
        self.demo_mode = demo_mode
        self.call_count = 0

        self.api_base = api_base

        if not demo_mode:
            try:
                import httpx
                self.client = httpx.Client(
                    base_url=self.api_base,
                    headers={"Authorization": f"Bearer {api_key}"}
                )
            except ImportError:
                logger.warning("httpx not installed; running in demo mode only")
                self.demo_mode = True
    
    def extract_position_requirements(self, position_text: str) -> LLMResponse:
        """Extract competencies and keywords from position description/JOA"""
        prompt = (
            "Extract all basic requirements, competencies, keywords, and qualifications from this position description. Output as JSON with the following structure:\n"
            "{\n"
            '    "competencies": [\n'
            '        {"name": "string", "description": "string", "examples": ["string"]}\n'
            '    ],\n'
            '    "keywords": ["string"],\n'
            '    "minimum_qualifications": {"experience_years": number, "grade_level": "string", "specialized_experience": "string"},\n'
            '    "required_documents": ["string"],\n'
            '    "summary": "string"\n'
            "}\n\n"
            "POSITION DESCRIPTION:\n"
            + position_text
            + "\n\nReturn ONLY valid JSON, no additional text."
        )

        return self._call_grok(prompt)
    
    def extract_resume_content(self, resume_text: str) -> LLMResponse:
        """Extract structured data from resume"""
        prompt = (
            "Extract structured information from this resume. Output as JSON:\n"
            "{\n"
            '    "candidate_name": "string",\n'
            '    "email": "string",\n'
            '    "phone": "string",\n'
            '    "years_total_experience": number,\n'
            '    "professional_summary": "string",\n'
            '    "experience": [\n'
            '        {"job_title": "string", "employer": "string", "duration_years": number, "key_duties": ["string"]}\n'
            '    ],\n'
            '    "education": [\n'
            '        {"degree": "string", "field": "string", "institution": "string", "graduation_year": number}\n'
            '    ],\n'
            '    "skills": ["string"],\n'
            '    "certifications": ["string"]\n'
            "}\n\n"
            "RESUME:\n"
            + resume_text
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def extract_sf50_content(self, sf50_text: str) -> LLMResponse:
        """Extract relevant data from SF-50 form"""
        prompt = (
            "Extract relevant information from this SF-50 form. Output as JSON:\n"
            "{\n"
            '    "employee_name": "string",\n'
            '    "current_position": "string",\n'
            '    "current_grade": "string",\n'
            '    "agency": "string",\n'
            '    "time_in_grade_years": number,\n'
            '    "tenure": "string",\n'
            '    "employment_status": "string",\n'
            '    "ctap_eligible": boolean,\n'
            '    "ictap_eligible": boolean,\n'
            '    "notes": "string"\n'
            "}\n\n"
            "SF-50 CONTENT:\n"
            + sf50_text
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def extract_dd214_content(self, dd214_text: str) -> LLMResponse:
        """Extract military service info from DD-214"""
        prompt = (
            "Extract military service information from this DD-214. Output as JSON:\n"
            "{\n"
            '    "service_member_name": "string",\n'
            '    "service_branch": "string",\n'
            '    "character_of_service": "string",\n'
            '    "type_of_separation": "string",\n'
            '    "disability_rating": number,\n'
            '    "service_start_date": "YYYY-MM-DD",\n'
            '    "service_end_date": "YYYY-MM-DD",\n'
            '    "total_service_years": number,\n'
            '    "is_honorable_discharge": boolean,\n'
            '    "disability_compensation": boolean\n'
            "}\n\n"
            "DD-214 CONTENT:\n"
            + dd214_text
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def match_resume_to_requirements(self, resume_data: Dict, requirements: Dict, 
                                     position_text: str) -> LLMResponse:
        """Compare resume against position requirements and rate candidate"""
        competencies_list = json.dumps(requirements.get("competencies", []), indent=2)
        keywords_list = ", ".join(requirements.get("keywords", []))
        
        prompt = (
            "Compare this resume against the position requirements. Rate the candidate on each competency on a 1-5 scale.\nIMPORTANT: Do not infer; only use explicit text from the resume. If something is not explicitly stated, rate it lower.\n\n"
            "COMPETENCIES TO MATCH:\n"
            + competencies_list
            + "\n\nKEY KEYWORDS: "
            + keywords_list
            + "\n\nRESUME DATA:\n"
            + json.dumps(resume_data, indent=2)
            + "\n\nPOSITION TEXT:\n"
            + position_text[:2000]
            + "\n\nOutput as JSON:\n"
            + "{\n"
            '    "overall_qualification_score": number,\n'
            '    "overall_recommendation": "Qualified|Not Qualified",\n'
            '    "competency_ratings": [\n'
            '        {"competency": "string", "rating": number, "evidence": "string"}\n'
            '    ],\n'
            '    "keyword_match_percentage": number,\n'
            '    "key_strengths": ["string"],\n'
            '    "gaps": ["string"],\n'
            '    "recommendation_justification": "string",\n'
            '    "confidence_level": number\n'
            "}\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def verify_hiring_priority(self, sf50_data: Dict, dd214_data: Dict, 
                              sf15_data: Optional[Dict] = None) -> LLMResponse:
        """Verify and prioritize candidate based on hiring preferences"""
        prompt = (
            "Determine hiring priority eligibility. Output as JSON:\n"
            "{\n"
            '    "ctap_eligible": boolean,\n'
            '    "ctap_well_qualified": boolean,\n'
            '    "ictap_eligible": boolean,\n'
            '    "veterans_preference_type": "none|5-point|10-point",\n'
            '    "disability_rating": number,\n'
            '    "eligible_relative": boolean,\n'
            '    "total_preference_points": number,\n'
            '    "priority_group": "CTAP|ICTAP|VETERANS_10_POINT|VETERANS_5_POINT|GENERAL",\n'
            '    "flags": ["string"],\n'
            '    "verification_notes": "string"\n'
            "}\n\n"
            "SF-50 DATA:\n"
            + json.dumps(sf50_data, indent=2)
            + "\n\nDD-214 DATA:\n"
            + json.dumps(dd214_data, indent=2)
            + "\n\nSF-15 DATA (if applicable):\n"
            + json.dumps(sf15_data or {}, indent=2)
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def detect_falsification_risks(self, resume_text: str, position_text: str, 
                                   supporting_docs: Dict) -> LLMResponse:
        """Scan for signs of falsification and inconsistencies"""
        prompt = (
            "Analyze this resume for signs of falsification and inconsistencies. Output as JSON:\n"
            "{\n"
            '    "risk_level": "low|medium|high",\n'
            '    "similarity_to_joa": number,\n'
            '    "verbatim_joa_copying": boolean,\n'
            '    "date_inconsistencies": ["string"],\n'
            '    "suspicious_patterns": ["string"],\n'
            '    "template_match_score": number,\n'
            '    "red_flags": ["string"],\n'
            '    "recommendation": "string"\n'
            "}\n\n"
            "RESUME:\n"
            + resume_text
            + "\n\nJOA/POSITION:\n"
            + position_text
            + "\n\nSUPPORTING DOCUMENTS FOR VERIFICATION:\n"
            + json.dumps(supporting_docs, indent=2)
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def generate_candidate_report(self, candidate_name: str, scores: Dict, 
                                 priority_info: Dict, matching_results: Dict) -> LLMResponse:
        """Generate a formatted report summary for a candidate"""
        prompt = (
            "Generate a professional report summary for this candidate. Output as JSON:\n"
            "{\n"
            '    "candidate_name": "string",\n'
            '    "qualification_status": "Qualified|Not Qualified",\n'
            '    "overall_score": number,\n'
            '    "priority_group": "string",\n'
            '    "preference_points": number,\n'
            '    "summary_paragraph": "string",\n'
            '    "strengths": ["string"],\n'
            '    "gaps": ["string"],\n'
            '    "key_evidence_snippets": ["string"],\n'
            '    "recommendation": "string",\n'
            '    "next_steps": ["string"]\n'
            "}\n\n"
            "CANDIDATE: "
            + candidate_name
            + "\nQUALIFICATION SCORES: \n"
            + json.dumps(scores, indent=2)
            + "\nPRIORITY INFO: \n"
            + json.dumps(priority_info, indent=2)
            + "\nMATCHING RESULTS: \n"
            + json.dumps(matching_results, indent=2)
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_grok(prompt)
    
    def _call_grok(self, prompt: str, max_retries: int = 3) -> LLMResponse:
        """Internal method to call Grok API"""
        self.call_count += 1

        if self.demo_mode:
            return self._mock_response(prompt)

        for attempt in range(max_retries):
            try:
                response = self.client.post(
                    "/chat/completions",
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.3,
                        "max_tokens": 4096
                    }
                )
                response.raise_for_status()
                result = response.json()

                raw_text = result.get("choices", [])[0].get("message", {}).get("content", "")
                parsed_data = self._parse_json_response(raw_text)

                return LLMResponse(
                    raw_text=raw_text,
                    parsed_data=parsed_data,
                    confidence=0.95
                )
            except Exception as e:
                logger.error(f"Grok API call {self.call_count} failed (attempt {attempt + 1}): {str(e)}")
                if attempt == max_retries - 1:
                    return LLMResponse(
                        raw_text="",
                        error=f"Failed after {max_retries} attempts: {str(e)}",
                        confidence=0.0
                    )
                time.sleep(2 ** attempt)

        return LLMResponse(raw_text="", error="Unknown error", confidence=0.0)


class GroqLLMClient:
    """Client for GROQ API - temporary provider. Mirrors Grok client interface.
    This class is intentionally similar to `GrokLLMClient` so the rest of the code
    can remain unchanged when switching providers.
    """

    def __init__(self, api_key: str, model: str = "groq-1", demo_mode: bool = False, api_base: str = "https://api.groq.ai/v1"):
        self.api_key = api_key
        self.model = model
        self.demo_mode = demo_mode
        self.call_count = 0
        self.api_base = api_base

        if not demo_mode:
            try:
                import httpx
                self.client = httpx.Client(
                    base_url=self.api_base,
                    headers={"Authorization": f"Bearer {api_key}"}
                )
            except ImportError:
                logger.warning("httpx not installed; running in demo mode only")
                self.demo_mode = True

    # Reuse the same public methods as GrokLLMClient for parity
    def extract_position_requirements(self, position_text: str) -> LLMResponse:
        prompt = (
            "Extract all basic requirements, competencies, keywords, and qualifications from this position description. Output as JSON with the following structure:\n"
            "{\n"
            '    "competencies": [\n'
            '        {"name": "string", "description": "string", "examples": ["string"]}\n'
            '    ],\n'
            '    "keywords": ["string"],\n'
            '    "minimum_qualifications": {"experience_years": number, "grade_level": "string", "specialized_experience": "string"},\n'
            '    "required_documents": ["string"],\n'
            '    "summary": "string"\n'
            "}\n\n"
            "POSITION DESCRIPTION:\n"
            + position_text
            + "\n\nReturn ONLY valid JSON, no additional text."
        )

        return self._call_groq(prompt)

    def extract_resume_content(self, resume_text: str) -> LLMResponse:
        prompt = (
            "Extract structured information from this resume. Output as JSON:\n"
            "{\n"
            '    "candidate_name": "string",\n'
            '    "email": "string",\n'
            '    "phone": "string",\n'
            '    "years_total_experience": number,\n'
            '    "professional_summary": "string",\n'
            '    "experience": [\n'
            '        {"job_title": "string", "employer": "string", "duration_years": number, "key_duties": ["string"]}\n'
            '    ],\n'
            '    "education": [\n'
            '        {"degree": "string", "field": "string", "institution": "string", "graduation_year": number}\n'
            '    ],\n'
            '    "skills": ["string"],\n'
            '    "certifications": ["string"]\n'
            "}\n\n"
            "RESUME:\n"
            + resume_text
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def extract_sf50_content(self, sf50_text: str) -> LLMResponse:
        prompt = (
            "Extract relevant information from this SF-50 form. Output as JSON:\n"
            "{\n"
            '    "employee_name": "string",\n'
            '    "current_position": "string",\n'
            '    "current_grade": "string",\n'
            '    "agency": "string",\n'
            '    "time_in_grade_years": number,\n'
            '    "tenure": "string",\n'
            '    "employment_status": "string",\n'
            '    "ctap_eligible": boolean,\n'
            '    "ictap_eligible": boolean,\n'
            '    "notes": "string"\n'
            "}\n\n"
            "SF-50 CONTENT:\n"
            + sf50_text
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def extract_dd214_content(self, dd214_text: str) -> LLMResponse:
        prompt = (
            "Extract military service information from this DD-214. Output as JSON:\n"
            "{\n"
            '    "service_member_name": "string",\n'
            '    "service_branch": "string",\n'
            '    "character_of_service": "string",\n'
            '    "type_of_separation": "string",\n'
            '    "disability_rating": number,\n'
            '    "service_start_date": "YYYY-MM-DD",\n'
            '    "service_end_date": "YYYY-MM-DD",\n'
            '    "total_service_years": number,\n'
            '    "is_honorable_discharge": boolean,\n'
            '    "disability_compensation": boolean\n'
            "}\n\n"
            "DD-214 CONTENT:\n"
            + dd214_text
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def match_resume_to_requirements(self, resume_data: Dict, requirements: Dict,
                                     position_text: str) -> LLMResponse:
        competencies_list = json.dumps(requirements.get("competencies", []), indent=2)
        keywords_list = ", ".join(requirements.get("keywords", []))

        prompt = (
            "Compare this resume against the position requirements. Rate the candidate on each competency on a 1-5 scale.\nIMPORTANT: Do not infer; only use explicit text from the resume. If something is not explicitly stated, rate it lower.\n\n"
            "COMPETENCIES TO MATCH:\n"
            + competencies_list
            + "\n\nKEY KEYWORDS: "
            + keywords_list
            + "\n\nRESUME DATA:\n"
            + json.dumps(resume_data, indent=2)
            + "\n\nPOSITION TEXT:\n"
            + position_text[:2000]
            + "\n\nOutput as JSON:\n"
            + "{\n"
            '    "overall_qualification_score": number,\n'
            '    "overall_recommendation": "Qualified|Not Qualified",\n'
            '    "competency_ratings": [\n'
            '        {"competency": "string", "rating": number, "evidence": "string"}\n'
            '    ],\n'
            '    "keyword_match_percentage": number,\n'
            '    "key_strengths": ["string"],\n'
            '    "gaps": ["string"],\n'
            '    "recommendation_justification": "string",\n'
            '    "confidence_level": number\n'
            "}\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def verify_hiring_priority(self, sf50_data: Dict, dd214_data: Dict,
                              sf15_data: Optional[Dict] = None) -> LLMResponse:
        prompt = (
            "Determine hiring priority eligibility. Output as JSON:\n"
            "{\n"
            '    "ctap_eligible": boolean,\n'
            '    "ctap_well_qualified": boolean,\n'
            '    "ictap_eligible": boolean,\n'
            '    "veterans_preference_type": "none|5-point|10-point",\n'
            '    "disability_rating": number,\n'
            '    "eligible_relative": boolean,\n'
            '    "total_preference_points": number,\n'
            '    "priority_group": "CTAP|ICTAP|VETERANS_10_POINT|VETERANS_5_POINT|GENERAL",\n'
            '    "flags": ["string"],\n'
            '    "verification_notes": "string"\n'
            "}\n\n"
            "SF-50 DATA:\n"
            + json.dumps(sf50_data, indent=2)
            + "\n\nDD-214 DATA:\n"
            + json.dumps(dd214_data, indent=2)
            + "\n\nSF-15 DATA (if applicable):\n"
            + json.dumps(sf15_data or {}, indent=2)
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def detect_falsification_risks(self, resume_text: str, position_text: str,
                                   supporting_docs: Dict) -> LLMResponse:
        prompt = (
            "Analyze this resume for signs of falsification and inconsistencies. Output as JSON:\n"
            "{\n"
            '    "risk_level": "low|medium|high",\n'
            '    "similarity_to_joa": number,\n'
            '    "verbatim_joa_copying": boolean,\n'
            '    "date_inconsistencies": ["string"],\n'
            '    "suspicious_patterns": ["string"],\n'
            '    "template_match_score": number,\n'
            '    "red_flags": ["string"],\n'
            '    "recommendation": "string"\n'
            "}\n\n"
            "RESUME:\n"
            + resume_text
            + "\n\nJOA/POSITION:\n"
            + position_text
            + "\n\nSUPPORTING DOCUMENTS FOR VERIFICATION:\n"
            + json.dumps(supporting_docs, indent=2)
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def generate_candidate_report(self, candidate_name: str, scores: Dict,
                                 priority_info: Dict, matching_results: Dict) -> LLMResponse:
        prompt = (
            "Generate a professional report summary for this candidate. Output as JSON:\n"
            "{\n"
            '    "candidate_name": "string",\n'
            '    "qualification_status": "Qualified|Not Qualified",\n'
            '    "overall_score": number,\n'
            '    "priority_group": "string",\n'
            '    "preference_points": number,\n'
            '    "summary_paragraph": "string",\n'
            '    "strengths": ["string"],\n'
            '    "gaps": ["string"],\n'
            '    "key_evidence_snippets": ["string"],\n'
            '    "recommendation": "string",\n'
            '    "next_steps": ["string"]\n'
            "}\n\nCANDIDATE: "
            + candidate_name
            + "\nQUALIFICATION SCORES: \n"
            + json.dumps(scores, indent=2)
            + "\nPRIORITY INFO: \n"
            + json.dumps(priority_info, indent=2)
            + "\nMATCHING RESULTS: \n"
            + json.dumps(matching_results, indent=2)
            + "\n\nReturn ONLY valid JSON."
        )

        return self._call_groq(prompt)

    def _call_groq(self, prompt: str, max_retries: int = 3) -> LLMResponse:
        """Internal method to call GROQ API (temporary provider)."""
        self.call_count += 1

        if self.demo_mode:
            return self._mock_response(prompt)

        for attempt in range(max_retries):
            try:
                # The exact GROQ API payload may differ; keep a common compatible structure.
                response = self.client.post(
                    "/chat/completions",
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.3,
                        "max_tokens": 4096
                    }
                )
                response.raise_for_status()
                result = response.json()

                raw_text = result.get("choices", [])[0].get("message", {}).get("content", "")
                parsed_data = self._parse_json_response(raw_text)

                return LLMResponse(raw_text=raw_text, parsed_data=parsed_data, confidence=0.95)
            except Exception as e:
                logger.error(f"GROQ API call {self.call_count} failed (attempt {attempt + 1}): {str(e)}")
                if attempt == max_retries - 1:
                    return LLMResponse(raw_text="", error=f"Failed after {max_retries} attempts: {str(e)}", confidence=0.0)
                time.sleep(2 ** attempt)

        return LLMResponse(raw_text="", error="Unknown error", confidence=0.0)
    
    def _mock_response(self, prompt: str) -> LLMResponse:
        """Generate mock response for demo mode"""
        time.sleep(0.1)  # Simulate API delay
        
        prompt_lower = prompt.lower()
        
        # Return realistic mock JSON based on prompt content
        if "extract" in prompt_lower and ("competencies" in prompt_lower or "requirements" in prompt_lower):
            mock_data = {
                "competencies": [
                    {"name": "Attention to Detail", "description": "Careful and thorough work", "examples": ["error checking", "thorough review"]},
                    {"name": "Customer Service", "description": "Professional interaction with stakeholders", "examples": ["communication", "problem resolution"]},
                    {"name": "Problem Solving", "description": "Analytical thinking and resolution", "examples": ["data analysis", "decision making"]}
                ],
                "keywords": ["analysis", "communication", "leadership", "thorough", "federal", "hiring", "resume", "screening"],
                "minimum_qualifications": {"experience_years": 3, "grade_level": "GS-9", "specialized_experience": "Federal HR experience"},
                "required_documents": ["resume", "SF-50"],
                "summary": "HR Specialist position requiring federal experience"
            }
        elif "extract" in prompt_lower and "resume" in prompt_lower:
            mock_data = {
                "candidate_name": "John Smith",
                "email": "john.smith@email.com",
                "phone": "555-0123",
                "years_total_experience": 5,
                "professional_summary": "Experienced HR professional",
                "experience": [
                    {"job_title": "HR Specialist", "employer": "Federal Agency", "duration_years": 3, "key_duties": ["resume review", "qualification assessment", "recruitment"]},
                    {"job_title": "HR Assistant", "employer": "Private Sector", "duration_years": 2, "key_duties": ["administrative", "data entry"]}
                ],
                "education": [{"degree": "Bachelor's", "field": "Human Resources", "institution": "State University", "graduation_year": 2015}],
                "skills": ["recruitment", "communication", "data analysis", "resume review", "federal hiring"],
                "certifications": ["PHR"]
            }
        elif "extract" in prompt_lower and "sf-50" in prompt_lower:
            mock_data = {
                "employee_name": "John Smith",
                "current_position": "HR Specialist",
                "current_grade": "GS-9",
                "agency": "HHS",
                "time_in_grade_years": 4,
                "tenure": "Permanent",
                "employment_status": "Currently Employed",
                "ctap_eligible": False,
                "ictap_eligible": False,
                "notes": "Employee in good standing"
            }
        elif "extract" in prompt_lower and "dd-214" in prompt_lower:
            mock_data = {
                "service_member_name": "John Smith",
                "service_branch": "Army",
                "character_of_service": "Honorable",
                "type_of_separation": "Honorable Discharge",
                "disability_rating": 0,
                "service_start_date": "2015-06-12",
                "service_end_date": "2019-06-11",
                "total_service_years": 4,
                "is_honorable_discharge": True,
                "disability_compensation": False
            }
        elif "compare" in prompt_lower and ("rate" in prompt_lower or "competency" in prompt_lower):
            # Attempt to make mock comparison responses sensitive to resume content in the prompt.
            # Look for common indicators in the prompt JSON of resume data and adjust ratings.
            try:
                # Extract the resume JSON block placed between the literal markers
                # "RESUME DATA:" and "\n\nPOSITION TEXT" in the generated prompt.
                resume_text_blob = ""
                resume_block_match = re.search(r"RESUME DATA:\\n(\\{.*?\\})\\n\\nPOSITION TEXT", prompt, re.DOTALL)
                if resume_block_match:
                    resume_text_blob = resume_block_match.group(1)
                else:
                    # Fallback: try to find the block after the phrase 'RESUME DATA:' up to end
                    resume_block_match = re.search(r"RESUME DATA:\\n(\\{.*\\})", prompt, re.DOTALL)
                    if resume_block_match:
                        resume_text_blob = resume_block_match.group(1)
                    else:
                        # As last resort, try to extract any JSON-looking object from the prompt
                        json_match = re.search(r"(\\{.*\\})", prompt, re.DOTALL)
                        resume_text_blob = json_match.group(1) if json_match else prompt

                resume_lower = resume_text_blob.lower()

                # Heuristics for competency signals
                attention_score = 1
                customer_score = 1
                problem_score = 1

                # Detect explicit positive signals
                if any(k in resume_lower for k in ["resume review", "detailed review", "attention to detail", "thorough"]):
                    attention_score = 5
                elif any(k in resume_lower for k in ["review", "records management", "documentation"]):
                    attention_score = 4

                # Detect negations or qualifiers that reduce implied experience
                if any(neg in resume_lower for neg in ["limited", "no experience", "lacks", "few", "not experienced"]):
                    # If there's a negative qualifier near relevant keywords, reduce the attention score
                    attention_score = max(1, attention_score - 4)

                if any(k in resume_lower for k in ["customer", "client", "customer service", "stakeholder", "service"]):
                    customer_score = 4
                if any(k in resume_lower for k in ["manager", "supervised", "lead", "managed"]):
                    customer_score = max(customer_score, 5)
                if any(neg in resume_lower for neg in ["limited", "lacks", "no experience", "not experienced"]):
                    customer_score = max(1, customer_score - 3)

                if any(k in resume_lower for k in ["problem", "resolve", "solution", "analysis", "improv"]):
                    problem_score = 4
                if any(k in resume_lower for k in ["data analysis", "analytical"]):
                    problem_score = max(problem_score, 5)
                if any(neg in resume_lower for neg in ["limited", "lacks", "no experience", "not experienced"]):
                    problem_score = max(1, problem_score - 3)

                # Build competency ratings list
                comp_ratings = [
                    {"competency": "Attention to Detail", "rating": attention_score, "evidence": "Heuristic match from resume text"},
                    {"competency": "Customer Service", "rating": customer_score, "evidence": "Heuristic match from resume text"},
                    {"competency": "Problem Solving", "rating": problem_score, "evidence": "Heuristic match from resume text"}
                ]

                avg_rating = sum(r["rating"] for r in comp_ratings) / len(comp_ratings)
                overall_score = int((avg_rating / 5.0) * 100)

                mock_data = {
                    "overall_qualification_score": overall_score,
                    "overall_recommendation": "Qualified" if overall_score >= 70 else "Not Qualified",
                    "competency_ratings": comp_ratings,
                    "keyword_match_percentage": min(100, max(0, int(overall_score * 0.9))),
                    "key_strengths": [],
                    "gaps": [],
                    "recommendation_justification": "Heuristic demo scoring based on resume text",
                    "confidence_level": 0.75
                }
            except Exception:
                # Fallback: return conservative, empty/default values to avoid exposing realistic-looking data
                mock_data = {
                    "overall_qualification_score": 0,
                    "overall_recommendation": "Not Assessed",
                    "competency_ratings": [],
                    "keyword_match_percentage": 0,
                    "key_strengths": [],
                    "gaps": [],
                    "recommendation_justification": "No reliable mock could be generated; defaulting to empty assessment",
                    "confidence_level": 0.0,
                    "mock_response": True
                }
        elif "eligible" in prompt_lower and ("sf-50" in prompt_lower or "dd-214" in prompt_lower):
            mock_data = {
                "ctap_eligible": False,
                "ctap_well_qualified": False,
                "ictap_eligible": False,
                "veterans_preference_type": "5-point",
                "disability_rating": 0,
                "eligible_relative": False,
                "total_preference_points": 5,
                "priority_group": "VETERANS_5_POINT",
                "flags": [],
                "verification_notes": "Honorable discharge verified; 5-point veteran preference applies"
            }
        elif "falsif" in prompt_lower:
            mock_data = {
                "risk_level": "low",
                "similarity_to_joa": 25,
                "verbatim_joa_copying": False,
                "date_inconsistencies": [],
                "suspicious_patterns": [],
                "template_match_score": 15,
                "red_flags": [],
                "recommendation": "LOW RISK: Resume appears authentic"
            }
        else:
            mock_data = {"status": "processed", "mock_response": True}
        
        return LLMResponse(
            raw_text=json.dumps(mock_data),
            parsed_data=mock_data,
            confidence=0.9
        )
    
    def _parse_json_response(self, text: str) -> Optional[Dict]:
        """Parse JSON from LLM response"""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(text)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON from response: {text[:200]}")
            return None


def create_llm_client(demo_mode: bool = True):
    """Factory function to create the configured LLM client.

    Returns an instance of the provider client (GroqLLMClient or GrokLLMClient)
    depending on `config.settings.LLM_PROVIDER`.
    """
    from config.settings import (
        LLM_PROVIDER, DEMO_MODE,
        GROQ_API_KEY, GROQ_MODEL, GROQ_API_BASE,
        GROK_API_KEY, GROK_MODEL, GROK_API_BASE,
    )

    provider = (LLM_PROVIDER or "GROQ").upper()
    effective_demo = demo_mode or DEMO_MODE

    if provider == "GROQ":
        api_key = GROQ_API_KEY or GROK_API_KEY
        model = GROQ_MODEL or GROK_MODEL
        return GroqLLMClient(api_key=api_key, model=model, demo_mode=effective_demo, api_base=GROQ_API_BASE)
        # return GrokLLMClient(api_key=api_key, model=model, demo_mode=effective_demo, api_base=GROQ_API_BASE)
    else:
        # Default to Grok client for backwards compatibility
        api_key = GROK_API_KEY
        model = GROK_MODEL
        return GrokLLMClient(api_key=api_key, model=model, demo_mode=effective_demo, api_base=GROK_API_BASE)
