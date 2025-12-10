"""
LLM Integration Module - Handles Grok API calls and prompt management
"""
import json
import logging
import time
from typing import Dict, List, Any, Optional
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
    """Client for Grok LLM API - handles all LLM interactions"""
    
    def __init__(self, api_key: str, model: str = "grok-2", demo_mode: bool = False):
        self.api_key = api_key
        self.model = model
        self.demo_mode = demo_mode
        self.call_count = 0
        
        if not demo_mode:
            try:
                import httpx
                self.client = httpx.Client(
                    base_url="https://api.x.ai/v1",
                    headers={"Authorization": f"Bearer {api_key}"}
                )
            except ImportError:
                logger.warning("httpx not installed; running in demo mode only")
                self.demo_mode = True
    
    def extract_position_requirements(self, position_text: str) -> LLMResponse:
        """Extract competencies and keywords from position description/JOA"""
        prompt = f"""Extract all basic requirements, competencies, keywords, and qualifications from this position description. Output as JSON with the following structure:
{{
    "competencies": [
        {{"name": "string", "description": "string", "examples": ["string"]}}
    ],
    "keywords": ["string"],
    "minimum_qualifications": {{"experience_years": number, "grade_level": "string", "specialized_experience": "string"}},
    "required_documents": ["string"],
    "summary": "string"
}}

POSITION DESCRIPTION:
{position_text}

Return ONLY valid JSON, no additional text."""
        
        return self._call_grok(prompt)
    
    def extract_resume_content(self, resume_text: str) -> LLMResponse:
        """Extract structured data from resume"""
        prompt = f"""Extract structured information from this resume. Output as JSON:
{{
    "candidate_name": "string",
    "email": "string",
    "phone": "string",
    "years_total_experience": number,
    "professional_summary": "string",
    "experience": [
        {{"job_title": "string", "employer": "string", "duration_years": number, "key_duties": ["string"]}}
    ],
    "education": [
        {{"degree": "string", "field": "string", "institution": "string", "graduation_year": number}}
    ],
    "skills": ["string"],
    "certifications": ["string"]
}}

RESUME:
{resume_text}

Return ONLY valid JSON."""
        
        return self._call_grok(prompt)
    
    def extract_sf50_content(self, sf50_text: str) -> LLMResponse:
        """Extract relevant data from SF-50 form"""
        prompt = f"""Extract relevant information from this SF-50 form. Output as JSON:
{{
    "employee_name": "string",
    "current_position": "string",
    "current_grade": "string",
    "agency": "string",
    "time_in_grade_years": number,
    "tenure": "string",
    "employment_status": "string",
    "ctap_eligible": boolean,
    "ictap_eligible": boolean,
    "notes": "string"
}}

SF-50 CONTENT:
{sf50_text}

Return ONLY valid JSON."""
        
        return self._call_grok(prompt)
    
    def extract_dd214_content(self, dd214_text: str) -> LLMResponse:
        """Extract military service info from DD-214"""
        prompt = f"""Extract military service information from this DD-214. Output as JSON:
{{
    "service_member_name": "string",
    "service_branch": "string",
    "character_of_service": "string",
    "type_of_separation": "string",
    "disability_rating": number,
    "service_start_date": "YYYY-MM-DD",
    "service_end_date": "YYYY-MM-DD",
    "total_service_years": number,
    "is_honorable_discharge": boolean,
    "disability_compensation": boolean
}}

DD-214 CONTENT:
{dd214_text}

Return ONLY valid JSON."""
        
        return self._call_grok(prompt)
    
    def match_resume_to_requirements(self, resume_data: Dict, requirements: Dict, 
                                     position_text: str) -> LLMResponse:
        """Compare resume against position requirements and rate candidate"""
        competencies_list = json.dumps(requirements.get("competencies", []), indent=2)
        keywords_list = ", ".join(requirements.get("keywords", []))
        
        prompt = f"""Compare this resume against the position requirements. Rate the candidate on each competency on a 1-5 scale.
IMPORTANT: Do not infer; only use explicit text from the resume. If something is not explicitly stated, rate it lower.

COMPETENCIES TO MATCH:
{competencies_list}

KEY KEYWORDS: {keywords_list}

RESUME DATA:
{json.dumps(resume_data, indent=2)}

POSITION TEXT:
{position_text[:2000]}

Output as JSON:
{{
    "overall_qualification_score": number,
    "overall_recommendation": "Qualified|Not Qualified",
    "competency_ratings": [
        {{"competency": "string", "rating": number, "evidence": "string"}}
    ],
    "keyword_match_percentage": number,
    "key_strengths": ["string"],
    "gaps": ["string"],
    "recommendation_justification": "string",
    "confidence_level": number
}}

Return ONLY valid JSON."""
        
        return self._call_grok(prompt)
    
    def verify_hiring_priority(self, sf50_data: Dict, dd214_data: Dict, 
                              sf15_data: Optional[Dict] = None) -> LLMResponse:
        """Verify and prioritize candidate based on hiring preferences"""
        prompt = f"""Determine hiring priority eligibility. Output as JSON:
{{
    "ctap_eligible": boolean,
    "ctap_well_qualified": boolean,
    "ictap_eligible": boolean,
    "veterans_preference_type": "none|5-point|10-point",
    "disability_rating": number,
    "eligible_relative": boolean,
    "total_preference_points": number,
    "priority_group": "CTAP|ICTAP|VETERANS_10_POINT|VETERANS_5_POINT|GENERAL",
    "flags": ["string"],
    "verification_notes": "string"
}}

SF-50 DATA:
{json.dumps(sf50_data, indent=2)}

DD-214 DATA:
{json.dumps(dd214_data, indent=2)}

SF-15 DATA (if applicable):
{json.dumps(sf15_data or {}, indent=2)}

Return ONLY valid JSON."""
        
        return self._call_grok(prompt)
    
    def detect_falsification_risks(self, resume_text: str, position_text: str, 
                                   supporting_docs: Dict) -> LLMResponse:
        """Scan for signs of falsification and inconsistencies"""
        prompt = f"""Analyze this resume for signs of falsification and inconsistencies. Output as JSON:
{{
    "risk_level": "low|medium|high",
    "similarity_to_joa": number,
    "verbatim_joa_copying": boolean,
    "date_inconsistencies": ["string"],
    "suspicious_patterns": ["string"],
    "template_match_score": number,
    "red_flags": ["string"],
    "recommendation": "string"
}}

RESUME:
{resume_text}

JOA/POSITION:
{position_text}

SUPPORTING DOCUMENTS FOR VERIFICATION:
{json.dumps(supporting_docs, indent=2)}

Return ONLY valid JSON."""
        
        return self._call_grok(prompt)
    
    def generate_candidate_report(self, candidate_name: str, scores: Dict, 
                                 priority_info: Dict, matching_results: Dict) -> LLMResponse:
        """Generate a formatted report summary for a candidate"""
        prompt = f"""Generate a professional report summary for this candidate. Output as JSON:
{{
    "candidate_name": "string",
    "qualification_status": "Qualified|Not Qualified",
    "overall_score": number,
    "priority_group": "string",
    "preference_points": number,
    "summary_paragraph": "string",
    "strengths": ["string"],
    "gaps": ["string"],
    "key_evidence_snippets": ["string"],
    "recommendation": "string",
    "next_steps": ["string"]
}}

CANDIDATE: {candidate_name}
QUALIFICATION SCORES: {json.dumps(scores, indent=2)}
PRIORITY INFO: {json.dumps(priority_info, indent=2)}
MATCHING RESULTS: {json.dumps(matching_results, indent=2)}

Return ONLY valid JSON."""
        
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
                
                raw_text = result["choices"][0]["message"]["content"]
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
            mock_data = {
                "overall_qualification_score": 80,
                "overall_recommendation": "Qualified",
                "competency_ratings": [
                    {"competency": "Attention to Detail", "rating": 4, "evidence": "Resume shows experience with resume review and thorough document analysis"},
                    {"competency": "Customer Service", "rating": 4, "evidence": "Describes communication with applicants and stakeholders"},
                    {"competency": "Problem Solving", "rating": 3, "evidence": "Limited evidence of analytical work described"}
                ],
                "keyword_match_percentage": 75,
                "key_strengths": ["Federal HR experience", "Resume review expertise"],
                "gaps": ["Limited supervisory experience"],
                "recommendation_justification": "Candidate demonstrates strong qualifications in federal HR and resume assessment",
                "confidence_level": 0.85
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


def create_llm_client(demo_mode: bool = True) -> GrokLLMClient:
    """Factory function to create LLM client"""
    from config.settings import GROK_API_KEY, GROK_MODEL, DEMO_MODE
    return GrokLLMClient(
        api_key=GROK_API_KEY,
        model=GROK_MODEL,
        demo_mode=demo_mode or DEMO_MODE
    )
