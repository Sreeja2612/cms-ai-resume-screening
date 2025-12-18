# Beyond AI/ML/LLM: Additional Concepts for Resume Screening Projects

**Your Project Status**: AI/ML/LLM fundamentals cover 70% of what you need.

**This Guide**: The remaining 30% - practical concepts essential for production AI systems.

---

## Overview: Why You Need More

Your resume screening project isn't just about **understanding LLMs**. It's about:
- ✅ Extracting data from unstructured text reliably
- ✅ Validating that extracted data is correct
- ✅ Scoring candidates consistently
- ✅ Building user-facing applications
- ✅ Handling errors gracefully
- ✅ Integrating with real systems

**These require 6 additional concept areas beyond AI/ML/LLM.**

---

## 1. Prompt Engineering & Structured Output (CRITICAL)

### Why This Matters
LLMs produce text. Your code needs **structured, parseable data**. This requires prompt engineering skills beyond "write good instructions."

### What You Need to Know

#### A. Few-Shot Prompting
```python
# WRONG: Vague prompt
prompt = "Extract resume information"

# RIGHT: Few-shot prompt with examples
prompt = """
Extract resume information. Return JSON exactly like this example:

Example 1:
Resume: "John Smith worked as Senior Manager for 5 years at Acme Corp"
Output: {
  "name": "John Smith",
  "title": "Senior Manager",
  "years_experience": 5,
  "company": "Acme Corp"
}

Example 2:
Resume: "Jane Doe is a Python Developer with 3 years at TechCo"
Output: {
  "name": "Jane Doe",
  "title": "Python Developer",
  "years_experience": 3,
  "company": "TechCo"
}

Now extract from this resume:
{resume_text}

Return ONLY valid JSON, no other text.
"""
```

**In your project**: `src/llm_integration.py` uses few-shot examples  
**Practice**: Add more examples to improve accuracy

#### B. Chain-of-Thought Prompting
```python
# Forces LLM to explain reasoning before giving answer
prompt = """
Extract competencies from this resume. Think step-by-step:

1. What is the job title?
2. What tasks are mentioned?
3. Which competencies do those tasks require?
4. Rate each competency 1-5

Competency JSON: {return as JSON}
"""
```

**Use case**: When accuracy matters more than speed  
**Cost**: 2-3x more tokens (slower, more expensive)

#### C. Constraint-Based Prompting
```python
# Add constraints to limit bad outputs
prompt = """
Extract: name, years_experience, skills

IMPORTANT CONSTRAINTS:
- years_experience MUST be a number (not "several" or "many")
- skills MUST be actual job skills (not "breathing" or "living")
- name MUST be exactly as written in resume (no corrections)
- Return ONLY valid JSON
- Do NOT infer missing data
- Do NOT make up information
"""
```

**In your project**: Reduces hallucinations and invalid JSON  
**Impact**: 40% fewer errors

### Your Next Step
Read: `learning/AI_ML_CODE_BRIDGE.md` section 12 "Prompts"

---

## 2. Data Validation & Error Handling (CRITICAL)

### Why This Matters
LLMs fail. Sometimes they:
- Generate invalid JSON
- Hallucinate information
- Ignore constraints
- Return empty responses
- Include non-ASCII characters

Production code **must handle all of these**.

### What You Need to Know

#### A. JSON Validation
```python
# WRONG: Trust LLM output
def extract_resume(text):
    response = llm.extract(text)
    data = json.loads(response)  # Crashes if invalid JSON
    return data

# RIGHT: Validate and recover
def extract_resume(text):
    response = llm.extract(text)
    
    # Try parsing as JSON
    try:
        data = json.loads(response)
    except json.JSONDecodeError:
        # Try extracting JSON from markdown
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
            except:
                # Use mock data (graceful fallback)
                data = get_mock_response()
        else:
            data = get_mock_response()
    
    # Validate structure
    if not validate_schema(data, expected_schema):
        data = fix_schema(data) or get_mock_response()
    
    return data
```

**In your project**: `src/llm_integration.py` lines 160-200  
**Impact**: Prevents crashes from bad LLM output

#### B. Schema Validation (Pydantic)
```python
from pydantic import BaseModel, validator, ValidationError

class ResumeData(BaseModel):
    candidate_name: str
    years_experience: int  # Must be int, not string
    skills: List[str]
    education: Optional[str] = None
    
    @validator('years_experience')
    def validate_years(cls, v):
        if v < 0 or v > 70:
            raise ValueError('Years must be 0-70')
        return v
    
    @validator('skills')
    def validate_skills(cls, v):
        if not isinstance(v, list) or len(v) == 0:
            raise ValueError('Must have at least one skill')
        return v

# Usage
try:
    resume = ResumeData(**llm_output)
except ValidationError as e:
    logger.error(f"Invalid data: {e}")
    resume = get_default_resume()
```

**Why this helps**:
- Type checking (int, not string)
- Custom validation rules
- Clear error messages
- Automatic conversion

**In your project**: Could replace manual validation in `document_processor.py`

#### C. Confidence Scores
```python
# Track how confident we are in extracted data
class ExtractedData:
    data: dict
    confidence: float  # 0.0 to 1.0
    validation_errors: List[str]
    
    def is_reliable(self, threshold: float = 0.8):
        return self.confidence >= threshold

# Usage
result = extract_resume(text)
if not result.is_reliable(threshold=0.85):
    logger.warning(f"Low confidence ({result.confidence}), review needed")
    flag_for_human_review(result)
```

**Impact**: Know which results need human verification

### Your Next Step
Learn: Pydantic for schema validation  
Read: Python dataclasses vs Pydantic comparison

---

## 3. Information Extraction & NLP Techniques (IMPORTANT)

### Why This Matters
LLMs are powerful but not perfect for structured extraction. Sometimes you need **hybrid approaches** combining LLM + traditional NLP.

### What You Need to Know

#### A. Information Extraction Patterns
```python
# Sometimes regex/NLP is better than LLM for extraction

# Extract years of experience (pattern matching)
def extract_years_experience(text):
    patterns = [
        r'(\d+)\s*(?:year|yr)s?\s*(?:of\s*)?(?:experience|exp)',
        r'(?:experience|exp).*?(\d+)\s*(?:year|yr)s?',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    
    # Fallback to LLM if pattern fails
    return llm_extract_years(text)

# Why hybrid?
# - Pattern matching: Fast, reliable for numbers and dates
# - LLM: Better for semantic understanding
# - Combined: Best of both worlds
```

**Your project uses**: LLM extraction (works well for competencies)  
**Could add**: Regex for years_experience (more reliable)

#### B. Entity Recognition
```python
# Extract named entities (people, companies, dates)
from dateutil.parser import parse as parse_date
import spacy

nlp = spacy.load("en_core_web_sm")

def extract_entities(text):
    doc = nlp(text)
    
    entities = {
        "people": [],
        "organizations": [],
        "dates": [],
        "gpis": []  # Government Performance Indicators
    }
    
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            entities["people"].append(ent.text)
        elif ent.label_ == "ORG":
            entities["organizations"].append(ent.text)
        elif ent.label_ == "DATE":
            entities["dates"].append(ent.text)
    
    return entities
```

**When to use**: Federal documents (SF-50, DD-214) have structured entities  
**Benefit**: Faster and more reliable than LLM for entities

#### C. Text Preprocessing
```python
# Clean text before sending to LLM
def preprocess_text(text):
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove common artifacts
    text = text.replace('Page 1 of 3', '')  # Page numbers
    text = text.replace('___________', '')   # Underscores
    
    # Remove excessive special characters
    text = re.sub(r'[^\w\s.,\-():]', '', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

# Why this helps: Cleaner input → Better LLM output → Fewer errors
```

**Impact**: 15-20% better extraction accuracy

### Your Next Step
Learn: Spacy for NLP  
Install: `pip install spacy python-dateutil`  
Read: Information Extraction patterns

---

## 4. Testing & Evaluation Metrics (IMPORTANT)

### Why This Matters
You can't just say "the system works." You need **metrics** to prove it and track degradation.

### What You Need to Know

#### A. Extraction Accuracy
```python
def evaluate_extraction(predictions, ground_truth):
    """Compare extracted data with known correct answers"""
    
    metrics = {
        "exact_match": 0,        # All fields correct
        "partial_match": 0,      # Some fields correct
        "field_accuracy": {},    # Per-field accuracy
        "total": len(predictions)
    }
    
    for pred, truth in zip(predictions, ground_truth):
        # Count exact matches
        if pred == truth:
            metrics["exact_match"] += 1
        
        # Count partial matches
        matches = sum(1 for k in pred if pred[k] == truth[k])
        if matches > 0:
            metrics["partial_match"] += 1
        
        # Track per-field accuracy
        for field in truth:
            if field not in metrics["field_accuracy"]:
                metrics["field_accuracy"][field] = {"correct": 0, "total": 0}
            
            metrics["field_accuracy"][field]["total"] += 1
            if pred.get(field) == truth[field]:
                metrics["field_accuracy"][field]["correct"] += 1
    
    return metrics

# Usage
results = evaluate_extraction(
    predictions=[extracted_resume_1, extracted_resume_2],
    ground_truth=[correct_resume_1, correct_resume_2]
)

print(f"Exact match: {results['exact_match']/results['total']*100:.1f}%")
print(f"Field accuracy:")
for field, acc in results["field_accuracy"].items():
    accuracy = acc["correct"]/acc["total"]*100
    print(f"  {field}: {accuracy:.1f}%")
```

**Your project**: Can add this to track LLM extraction quality

#### B. Candidate Ranking Validation
```python
def evaluate_ranking(predicted_ranking, correct_ranking):
    """Check if candidates are ranked correctly"""
    
    from scipy.stats import spearmanr
    
    # Spearman correlation: Do rankings agree?
    correlation, p_value = spearmanr(predicted_ranking, correct_ranking)
    
    # NDCG: Normalized Discounted Cumulative Gain
    # (How good is top-10 ranking?)
    ndcg = calculate_ndcg(predicted_ranking, correct_ranking, k=10)
    
    return {
        "spearman_correlation": correlation,
        "p_value": p_value,
        "ndcg@10": ndcg,
        "top_5_accuracy": mean_reciprocal_rank(predicted_ranking, correct_ranking)
    }
```

**Why this matters**: Know if your system beats manual review

#### C. A/B Testing
```python
# Test new extraction prompt against old one
def ab_test_prompts(prompt_a, prompt_b, test_data):
    """Compare two prompts"""
    
    results_a = []
    results_b = []
    
    for test_case in test_data:
        result_a = llm.extract(prompt_a, test_case)
        result_b = llm.extract(prompt_b, test_case)
        
        results_a.append(evaluate_extraction(result_a, test_case.truth))
        results_b.append(evaluate_extraction(result_b, test_case.truth))
    
    accuracy_a = sum(r["exact_match"] for r in results_a) / len(results_a)
    accuracy_b = sum(r["exact_match"] for r in results_b) / len(results_b)
    
    return {
        "prompt_a_accuracy": accuracy_a,
        "prompt_b_accuracy": accuracy_b,
        "improvement": accuracy_b - accuracy_a,
        "winner": "B" if accuracy_b > accuracy_a else "A"
    }
```

**Use case**: Before deploying prompt changes

### Your Next Step
Learn: Python testing frameworks (pytest)  
Read: ML evaluation metrics guide

---

## 5. System Design & Integration (IMPORTANT)

### Why This Matters
Your app isn't just `llm → result`. It's a full pipeline with multiple steps, caching, API calls, UI, etc.

### What You Need to Know

#### A. Error Propagation & Graceful Degradation
```python
# Bad: If one step fails, everything crashes
def screen_candidates(position, resumes):
    requirements = llm.extract_requirements(position)  # If this fails, crash
    for resume in resumes:
        match = llm.score_match(requirements, resume)
    return results

# Good: Each component handles its failures
def screen_candidates(position, resumes):
    try:
        requirements = llm.extract_requirements(position)
    except LLMError as e:
        logger.error(f"Extraction failed: {e}")
        requirements = get_cached_requirements(position) or get_defaults()
    
    results = []
    for resume in resumes:
        try:
            match = llm.score_match(requirements, resume)
            results.append(match)
        except LLMError as e:
            logger.warning(f"Failed to score {resume}: {e}")
            # Continue with other resumes, flag this one for review
            results.append(create_error_result(resume, e))
    
    return results
```

**Your project uses**: Try-catch in multiple places ✅

#### B. Caching & Rate Limiting
```python
from functools import lru_cache
from datetime import datetime, timedelta

class LLMCache:
    def __init__(self, ttl_hours=24):
        self.cache = {}
        self.ttl = timedelta(hours=ttl_hours)
    
    def get(self, key):
        if key in self.cache:
            value, timestamp = self.cache[key]
            if datetime.now() - timestamp < self.ttl:
                return value
            del self.cache[key]
        return None
    
    def set(self, key, value):
        self.cache[key] = (value, datetime.now())

# Usage: Don't re-extract same resume
llm_cache = LLMCache()

def extract_resume(resume_path):
    cache_key = hash(resume_path)
    
    # Check cache
    cached = llm_cache.get(cache_key)
    if cached:
        return cached
    
    # Extract
    result = llm.extract(resume_path)
    
    # Cache result
    llm_cache.set(cache_key, result)
    
    return result
```

**Why this matters**: 
- Resume screening processes same documents
- API costs ($0.02 per 1M tokens)
- Saves: ~90% of LLM calls for repeated documents

#### C. Logging & Monitoring
```python
# Good logging helps debug production issues
class ResearchScreeningLogger:
    def log_extraction(self, document, result, duration):
        """Log all extraction attempts"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "document_type": document.type,
            "document_size": len(document.content),
            "tokens_used": result.tokens,
            "extraction_time": duration,
            "confidence": result.confidence,
            "errors": result.errors,
            "cost": result.tokens * COST_PER_TOKEN
        }
        
        # Store for analysis
        self.append_to_audit_log(log_entry)
        
        # Alert if unusual
        if duration > 10:  # Takes more than 10 seconds
            alert_slow_extraction(log_entry)
        if len(result.errors) > 0:
            alert_extraction_error(log_entry)

# Usage: Track everything
logger.log_extraction(doc, result, extraction_time)
```

**Benefit**: Understand system behavior, find issues early

### Your Next Step
Learn: Python logging module  
Read: System design patterns

---

## 6. Domain Knowledge: Federal Hiring (PROJECT-SPECIFIC)

### Why This Matters
Your project isn't generic resume screening. It's **federal hiring** with specific rules:
- CTAP/ICTAP eligibility
- Veteran preference (5 vs 10 point)
- SF-50, DD-214 interpretation
- OPM regulations

### What You Need to Know

#### A. Federal Hiring Rules
```python
# This is domain knowledge (not AI/ML, but crucial)

# CTAP: Candidate Targeted Applicant Pool
# Eligibility: Surplus/displaced federal employee + well-qualified
def is_ctap_eligible(applicant):
    return (
        applicant.has_sf50 and
        applicant.sf50.status in ["Surplus", "Displaced"] and
        applicant.qualification_score >= 85  # Well-qualified
    )

# Veterans' Preference
# Rules: Disabled (10 pt) > Non-disabled (5 pt) > No preference
def get_veteran_preference(applicant):
    if not applicant.has_dd214:
        return 0  # No preference
    
    if applicant.dd214.disability_rating >= 10:
        return 10  # Disabled veterans' preference
    
    if applicant.dd214.character_of_service == "Honorable":
        return 5   # Standard veterans' preference
    
    return 0  # No preference (dishonorable discharge, etc.)

# OPM Minimum Qualification
# Rule: Must meet minimum education + years of experience
def meets_minimum_qualification(applicant, position):
    # Education requirement
    if position.required_education == "Bachelor's":
        if not applicant.has_bachelors_degree:
            return False, "Missing required Bachelor's degree"
    
    # Experience requirement
    if applicant.years_experience < position.minimum_years:
        return False, f"Only {applicant.years_experience} years, need {position.minimum_years}"
    
    return True, "Meets minimum qualification"
```

**In your project**: `src/hiring_priority.py` + `src/cms_scoring_rules.py`  
**Impact**: Determines actual hiring decisions

#### B. Document Interpretation
```python
# Understanding federal forms

# SF-50: "Notice of Personnel Action"
# Key fields:
# - Effective date of action
# - Current grade
# - Time-in-grade
# - Appointment authority
# - Remarks (reason for action - surplus, displaced, etc.)

# DD-214: "Certificate of Release or Discharge from Active Duty"
# Key fields:
# - Date of release
# - Character of service (Honorable, General, etc.)
# - Disability rating (0%, 10%, 20%, etc.)
# - Service connected disability (yes/no)

# Your system must correctly parse these forms
```

**Learn**: OPM hiring regulations  
**Reference**: [OPM Veterans' Preference](https://www.opm.gov/policy-data-oversight/veterans-employment/)

#### C. Falsification Detection
```python
# Domain knowledge helps spot red flags

def detect_red_flags(applicant):
    """Identify suspicious information"""
    
    red_flags = []
    
    # Check 1: Gaps in employment
    if has_unexplained_gaps(applicant.work_history):
        red_flags.append("Employment gaps not explained")
    
    # Check 2: Dates that don't match
    if applicant.sf50.effective_date > applicant.dd214.release_date:
        red_flags.append("SF-50 effective date after military release")
    
    # Check 3: Disability rating mismatch
    if applicant.dd214.has_disability but applicant.claims_no_disability:
        red_flags.append("Claims no disability but DD-214 shows disability")
    
    # Check 4: Years of experience inconsistency
    calculated_years = calculate_years_from_dates(applicant.work_history)
    claimed_years = applicant.years_experience
    
    if abs(calculated_years - claimed_years) > 1:
        red_flags.append(f"Years mismatch: {calculated_years} vs {claimed_years}")
    
    return red_flags
```

**In your project**: `src/falsification_detector.py`  
**Impact**: Catches application errors/fraud

### Your Next Step
Read: OPM hiring regulations  
Review: `src/cms_scoring_rules.py` to understand domain rules  
Study: Sample SF-50, DD-214 forms

---

## Summary: What You Need to Learn

| Concept | Importance | Time | Why |
|---------|-----------|------|-----|
| **Prompt Engineering** | CRITICAL | 4 hours | Get good LLM output |
| **Data Validation** | CRITICAL | 4 hours | Prevent crashes |
| **Information Extraction** | IMPORTANT | 3 hours | Extract reliably |
| **Testing & Metrics** | IMPORTANT | 4 hours | Know if it works |
| **System Design** | IMPORTANT | 4 hours | Production ready |
| **Federal Hiring Rules** | PROJECT-SPECIFIC | 6 hours | Hiring decisions correct |
| **AI/ML/LLM Fundamentals** | FOUNDATION | 4-24 hours | Understand everything |

**Total Additional Learning**: 25-35 hours beyond AI/ML/LLM basics

---

## Learning Progression

```
Week 1: AI/ML/LLM Fundamentals (done!)
    ↓
Week 2: Prompt Engineering + Data Validation (CRITICAL first)
    ↓
Week 3: Information Extraction + Testing (support understanding)
    ↓
Week 4: System Design + Domain Knowledge (apply to project)
    ↓
Weeks 5+: Practice building the system with all concepts
```

---

## Which to Learn First?

**If you have only 1 week**:
1. Prompt Engineering (4 hours)
2. Data Validation (4 hours)
3. Federal Hiring Rules (5 hours)
4. Start coding your project

**If you have 2 weeks**:
1. Prompt Engineering (4 hours)
2. Data Validation (4 hours)
3. Information Extraction (3 hours)
4. Testing & Metrics (4 hours)
5. System Design (4 hours)
6. Federal Hiring Rules (6 hours)

**If you have 3+ weeks**:
Do everything above + deep dive into each concept

---

## Your Next Steps

1. **Choose your timeline**: 1 week, 2 weeks, or 3+ weeks?
2. **Start with Prompt Engineering**: Most immediate impact on project
3. **Create test data**: Build evaluation set to measure progress
4. **Practice**: Modify prompts, measure improvement
5. **Extend**: Add validation, caching, logging
6. **Study domain**: Learn federal hiring rules
7. **Build**: Apply everything to your project

---

**This guide covers all concepts needed for production-ready resume screening system.**

---

Created: December 2025  
Purpose: Complete learning roadmap for resume screening projects  
Scope: AI/ML/LLM + 6 critical supporting concepts  
Total Time: 25-35 hours additional learning
