# Complete AI/ML/LLM Cheatsheet for Resume Screening Projects

**One-page reference for everything you need to know and implement.**

---

## PART 1: AI/ML/LLM FUNDAMENTALS (70% of what you need)

### Machine Learning Basics
| Concept | Definition | Your Project |
|---------|-----------|--------------|
| **Supervised Learning** | Learn from labeled examples (input + correct answer) | Grok has seen billions of labeled examples |
| **Features** | Inputs to the model | Resume text, position description |
| **Labels** | Desired outputs | "Qualified" or competency scores |
| **Training** | Learning process (adjusting weights) | Grok trained on internet text |
| **Prediction** | Using learned patterns on new data | Extracting resume competencies |
| **Overfitting** | Memorizing training data instead of learning | High temp (1.0) = more variation |

### Neural Networks (Layers → More Parameters → Better)
```
Input → [Neuron 1] → [Neuron 2] → Output
         [Neuron 3]   [Neuron 4]
            Layer1        Layer2

Your LLM (Grok-2): 70 BILLION neurons across 80+ layers
```

### Transformers (The Secret Sauce)
```
What:    How LLMs understand relationships between words
Why:     Attention mechanism = "which words relate to which?"
How:     All words compared simultaneously (not left-to-right)
Example: "managed team" ↔ "leadership" → semantic similarity
```

### Language Models (Token by Token)
```
Input:  "Extract resume data. Output as"
Model:  What comes next?
Output: "json" (90% probability), "csv" (5%), "xml" (5%)
        Picks "json" → Generates next token
        Repeats until done (generates full response)
```

### Large Language Models (= Big Language Models)
```
GPT-3:        175 billion parameters
Grok-2:       70 billion parameters  ← YOU ARE HERE
Claude:       100+ billion parameters

Bigger = Smarter, but costs more and slower
```

### Key LLM Concepts
```
Temperature:     0.3 = Consistent (for extraction)
                 0.7 = Creative (for writing)
                 YOUR SETTING: 0.3 (reliable extraction)

Max Tokens:      4096 = Response size limit
                 Controls cost + prevents runaway responses

Tokens:          ~4 characters each
                 Resume: ~2000 tokens
                 Cost: ~$0.00004 per resume

Prompts:         Instructions for LLMs
                 Good prompts = good outputs
```

---

## PART 2: THE 6 CRITICAL ADDITIONAL CONCEPTS (30% of what you need)

### CONCEPT 1: PROMPT ENGINEERING ⭐ CRITICAL

#### Few-Shot Prompting (Show Examples)
```python
# WRONG
"Extract resume information"

# RIGHT - Few-shot with examples
"""
Extract resume info. Output JSON:

Example 1:
Resume: "John Smith worked 5 years at Acme as Manager"
Output: {"name": "John Smith", "years": 5, "title": "Manager", "company": "Acme"}

Example 2:
Resume: "Jane Doe, 3 years as Developer at TechCo"
Output: {"name": "Jane Doe", "years": 3, "title": "Developer", "company": "TechCo"}

NOW EXTRACT FROM:
{resume_text}

Return ONLY valid JSON.
"""
```

#### Constraint-Based (Prevent Bad Outputs)
```python
CONSTRAINTS:
- years_experience MUST be a number (0-70)
- skills MUST be real job skills
- name MUST be EXACTLY as written (no corrections)
- Do NOT infer missing information
- Return ONLY valid JSON
- Do NOT make up data
```

#### Chain-of-Thought (Explain Reasoning)
```python
"Think step-by-step:
1. What is the job title?
2. What are the key tasks?
3. What competencies do those need?
4. Rate each 1-5

Output JSON: {...}"
```

**Impact**: ✅ 40-50% fewer errors, better quality output

---

### CONCEPT 2: DATA VALIDATION & ERROR HANDLING ⭐ CRITICAL

#### JSON Validation Pattern
```python
def parse_llm_response(response):
    # Try parsing as JSON
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        # Try extracting JSON from markdown
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
        # Fallback to mock data
        return get_mock_response()
```

#### Schema Validation (Pydantic)
```python
from pydantic import BaseModel, validator

class ResumeData(BaseModel):
    name: str
    years: int  # Must be int, not string
    skills: List[str]  # Must be list
    
    @validator('years')
    def years_valid(cls, v):
        if not (0 <= v <= 70):
            raise ValueError('Years must be 0-70')
        return v
```

#### Confidence Scoring
```python
result = ExtractedData(
    data={"name": "John", "years": 5},
    confidence=0.92,  # How sure are we? 0-1
    validation_errors=[]
)

if result.confidence < 0.8:
    flag_for_human_review(result)
```

**Impact**: ✅ Prevents crashes, catches bad data early

---

### CONCEPT 3: INFORMATION EXTRACTION TECHNIQUES

#### Regex Pattern Matching (Fast & Reliable for Specific Data)
```python
# Years of experience
patterns = [
    r'(\d+)\s*(?:year|yr)s?\s*(?:experience|exp)',
    r'(?:experience|exp).*?(\d+)\s*(?:year|yr)s?'
]

def extract_years(text):
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return llm_extract_years(text)  # Fallback to LLM

# Why? Faster, cheaper, more reliable than LLM for numbers
```

#### Named Entity Recognition (Spacy)
```python
import spacy

nlp = spacy.load("en_core_web_sm")
doc = nlp("John Smith worked at Acme Corp from 2020 to 2023")

for ent in doc.ents:
    print(ent.text, ent.label_)
    # John Smith PERSON
    # Acme Corp ORG
    # 2020 to 2023 DATE
```

#### Text Preprocessing (Cleaner Input = Better Output)
```python
def preprocess(text):
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Remove page numbers and headers
    text = re.sub(r'Page \d+ of \d+', '', text)
    # Normalize special chars
    text = re.sub(r'[^\w\s.,\-():]', '', text)
    return text.strip()

# Impact: 15-20% better extraction accuracy
```

**Impact**: ✅ Hybrid approach (LLM + regex) beats LLM alone

---

### CONCEPT 4: TESTING & EVALUATION METRICS

#### Extraction Accuracy
```python
def evaluate(predictions, ground_truth):
    exact_match = sum(1 for p, t in zip(predictions, ground_truth) if p == t)
    partial_match = sum(1 for p, t in zip(predictions, ground_truth) 
                       if compare_fields(p, t) > 0)
    
    return {
        "exact_match%": exact_match / len(predictions) * 100,
        "partial_match%": partial_match / len(predictions) * 100
    }

# Measure: Exact match (all fields correct) vs Partial (some fields correct)
```

#### Per-Field Accuracy
```python
# Track accuracy for each field separately
field_accuracy = {
    "name": 95,      # 95% correct
    "years": 87,     # 87% correct
    "skills": 92     # 92% correct
}

# Identify weak areas (years extraction needs improvement)
```

#### A/B Testing Prompts
```python
prompt_a = "Extract resume..."  # Current
prompt_b = "Extract resume..."  # New with more constraints

results_a = [test_case(p_a) for p_a in prompts_a]
results_b = [test_case(p_b) for p_b in prompts_b]

accuracy_a = sum_correct(results_a) / len(results_a)
accuracy_b = sum_correct(results_b) / len(results_b)

# Pick whichever is more accurate
```

**Impact**: ✅ Know what works, improve systematically

---

### CONCEPT 5: SYSTEM DESIGN & OPTIMIZATION

#### Error Handling & Graceful Degradation
```python
def screen_candidates(position, resumes):
    try:
        requirements = extract_requirements(position)
    except LLMError:
        logger.error("Failed to extract, using cache")
        requirements = get_cached(position) or get_defaults()
    
    results = []
    for resume in resumes:
        try:
            score = score_match(requirements, resume)
            results.append(score)
        except LLMError as e:
            logger.warning(f"Failed to score {resume}")
            results.append(create_error_result(resume, e))
    
    return results  # Never crash, always return something
```

#### Caching (Reduce API Costs)
```python
from functools import lru_cache

llm_cache = {}

def extract_resume(resume_path):
    key = hash(resume_path)
    
    # Check cache
    if key in llm_cache:
        return llm_cache[key]
    
    # Extract
    result = llm.extract(resume_path)
    
    # Cache
    llm_cache[key] = result
    
    return result

# Impact: 90% fewer API calls for repeated documents
```

#### Rate Limiting & Cost Control
```python
# Track tokens used
total_tokens = 0
cost_per_1m_tokens_input = 0.02
cost_per_1m_tokens_output = 0.10

for resume in resumes:
    result = llm.extract(resume)
    total_tokens += result.input_tokens + result.output_tokens

total_cost = (total_tokens / 1_000_000) * 0.05  # Average cost
logger.info(f"Total cost: ${total_cost:.2f}")
```

#### Logging for Debugging
```python
import logging

logger.info(f"Extracted from {doc.name}, confidence: {result.confidence}")
logger.warning(f"Low confidence extraction: {doc.name} ({result.confidence})")
logger.error(f"Failed to extract {doc.name}: {error}")

# Store audit log for compliance review
audit_log.append({
    "timestamp": datetime.now(),
    "document": doc.name,
    "tokens": result.tokens,
    "cost": result.cost,
    "confidence": result.confidence
})
```

**Impact**: ✅ Production-ready, fast, cheap, monitored

---

### CONCEPT 6: FEDERAL HIRING DOMAIN KNOWLEDGE

#### CTAP/ICTAP Eligibility
```python
def is_ctap_eligible(applicant):
    """Candidate Targeted Applicant Pool"""
    return (
        applicant.has_sf50 and
        applicant.sf50.status in ["Surplus", "Displaced"] and
        applicant.qualification_score >= 85  # Must be well-qualified
    )

def is_ictap_eligible(applicant):
    """Interagency Career Transition Assistance Plan"""
    return (
        applicant.separated_within_1_year and
        applicant.qualification_score >= 85
    )
```

#### Veterans' Preference
```python
def get_veteran_preference(applicant):
    if not applicant.has_dd214:
        return 0  # No preference
    
    if applicant.dd214.disability_rating >= 10:
        return 10  # Disabled vets preference (highest)
    
    if applicant.dd214.character == "Honorable":
        return 5   # Standard vets preference
    
    return 0  # No preference
```

#### Minimum Qualification
```python
def meets_minimum_qualification(applicant, position):
    # Check education
    if position.education_required == "Bachelor's":
        if not applicant.has_bachelors:
            return False, "Missing Bachelor's degree"
    
    # Check experience
    if applicant.years_exp < position.min_years:
        return False, f"Need {position.min_years} years, have {applicant.years_exp}"
    
    return True, "Meets minimum qualification"
```

#### Falsification Detection
```python
red_flags = []

# Check 1: Employment dates add up
calculated_years = sum_work_duration(applicant.jobs)
if abs(calculated_years - applicant.claimed_years) > 1:
    red_flags.append(f"Years mismatch: {calculated_years} vs {applicant.claimed_years}")

# Check 2: SF-50 dates make sense
if applicant.sf50.effective_date > applicant.dd214.release_date:
    red_flags.append("SF-50 after military release - impossible")

# Check 3: Disability rating consistency
if applicant.dd214.has_disability and not applicant.disability_claim:
    red_flags.append("DD-214 shows disability but claim says no")

return red_flags
```

**Impact**: ✅ Legally compliant, fraud detection, correct decisions

---

## QUICK REFERENCE: Common Patterns

### Extract and Validate Pattern
```python
def process_document(doc):
    # 1. Extract
    prompt = create_prompt(doc)
    response = llm.extract(prompt)
    
    # 2. Parse
    try:
        data = json.loads(response)
    except:
        match = re.search(r'\{.*\}', response, re.DOTALL)
        data = json.loads(match.group()) if match else {}
    
    # 3. Validate
    try:
        validated = DocumentSchema(**data)
    except ValidationError as e:
        logger.warning(f"Validation failed: {e}")
        return None
    
    # 4. Confidence
    confidence = calculate_confidence(data)
    if confidence < 0.8:
        flag_for_review(validated)
    
    return validated
```

### Score and Rank Pattern
```python
def score_candidates(position, applicants):
    scores = []
    
    for applicant in applicants:
        # 1. Extract requirements and experience
        requirements = extract_requirements(position)
        experience = extract_experience(applicant)
        
        # 2. Score competencies
        competency_scores = score_competencies(requirements, experience)
        
        # 3. Apply rules
        score = sum(competency_scores) / len(competency_scores) * 20
        if is_ctap_eligible(applicant):
            score = min(100, score + 10)  # CTAP boost
        if has_veteran_preference(applicant):
            score = min(100, score + veteran_points)  # Vet boost
        
        # 4. Flag issues
        if has_red_flags(applicant):
            flag = "⚠️ Verify"
        else:
            flag = "✓ Clean"
        
        scores.append({
            "name": applicant.name,
            "score": score,
            "eligibility": get_eligibility(score),
            "flag": flag,
            "priority": get_priority(applicant)
        })
    
    # 5. Rank
    return sorted(scores, key=lambda x: x['score'], reverse=True)
```

---

## IMPLEMENTATION CHECKLIST

### Phase 1: Foundations (Week 1)
- [ ] Read AI_ML_FUNDAMENTALS.md
- [ ] Understand transformers & attention
- [ ] Know what tokens are
- [ ] Understand temperature settings
- [ ] Know how language models generate text

### Phase 2: Prompt Engineering (Week 2) ⭐
- [ ] Read BEYOND_LLM_CONCEPTS.md section 1
- [ ] Write few-shot prompts with examples
- [ ] Add constraints to prompts
- [ ] Test different prompt versions
- [ ] Measure improvement with test data

### Phase 3: Data Validation (Week 2-3)
- [ ] Learn Pydantic schemas
- [ ] Add JSON validation to code
- [ ] Handle parsing errors gracefully
- [ ] Add confidence scoring
- [ ] Flag low-confidence results

### Phase 4: Information Extraction (Week 3)
- [ ] Learn regex patterns
- [ ] Install and learn Spacy
- [ ] Add hybrid extraction (LLM + regex)
- [ ] Preprocess text before LLM
- [ ] Measure accuracy improvement

### Phase 5: Testing & Metrics (Week 4)
- [ ] Create test dataset (30-50 resumes)
- [ ] Implement accuracy metrics
- [ ] Track per-field accuracy
- [ ] A/B test new prompts
- [ ] Document baseline metrics

### Phase 6: System Design (Week 4-5)
- [ ] Add error handling everywhere
- [ ] Implement caching
- [ ] Add logging for all steps
- [ ] Monitor API costs
- [ ] Handle edge cases

### Phase 7: Domain Knowledge (Week 5-6)
- [ ] Learn federal hiring rules
- [ ] Understand CTAP/ICTAP
- [ ] Learn Veterans' preference
- [ ] Study SF-50, DD-214 forms
- [ ] Implement falsification detection

---

## COST & PERFORMANCE TARGETS

### Cost Optimization
```
Per Resume Processing:
├─ Position extraction:     ~300 tokens  ($0.00003)
├─ Resume extraction:       ~2000 tokens ($0.00040)
├─ Competency matching:     ~500 tokens  ($0.00010)
├─ Priority evaluation:     ~200 tokens  ($0.00004)
└─ Falsification check:     ~300 tokens  ($0.00006)
                            ───────────────────────
TOTAL PER RESUME:          ~3300 tokens ($0.00063)

100 resumes: $0.063
1000 resumes: $0.63
10000 resumes: $6.30

Caching reduces by ~90%
```

### Accuracy Targets
```
Extraction:            85%+ exact match
Competency scoring:    90%+ per-field accuracy
Overall ranking:       85%+ correlation with manual review
Red flag detection:    95%+ recall (catch almost all issues)
```

---

## TROUBLESHOOTING

| Problem | Cause | Solution |
|---------|-------|----------|
| Invalid JSON from LLM | Temperature too high, prompt too vague | Lower temp (0.1-0.3), add constraints |
| Missing extracted fields | Prompt doesn't show format clearly | Add few-shot examples |
| Wrong competency scores | LLM doesn't understand domain | Add context, define competencies clearly |
| Crashes on bad input | No error handling | Add try-catch, validate schemas |
| Slow processing | No caching, re-extracting same docs | Add caching layer |
| High API costs | Inefficient prompts, no caching | Optimize prompts, use regex where possible |
| Wrong hiring decisions | Missing domain rules | Implement CTAP, vet pref, min qual checks |
| False positives on red flags | Overly strict rules | Calibrate thresholds, add human review step |

---

## KEY METRICS TO TRACK

```python
# Weekly dashboard
metrics = {
    "resumes_processed": 1423,
    "avg_extraction_confidence": 0.91,
    "low_confidence_flags": 47,  # Flagged for review
    "red_flags_found": 12,
    "avg_processing_time": 2.3,  # seconds
    "api_cost": 0.89,            # dollars
    "accuracy": 0.87,            # vs manual review
}
```

---

## FINAL TIPS

✅ **DO**:
- Use few-shot prompts with examples
- Validate all extracted data
- Cache everything possible
- Log all decisions (for audit)
- Test before deploying
- Monitor accuracy regularly
- Build with domain rules first

❌ **DON'T**:
- Trust LLM output without validation
- Send raw unpreprocessed text
- Ignore error cases
- Skip testing
- Hardcode domain rules (make them configurable)
- Deploy without accuracy baseline
- Make decisions without human review loop

---

## LINKS TO FULL GUIDES

- **AI/ML Fundamentals**: `learning/AI_ML_FUNDAMENTALS.md`
- **Beyond LLM Concepts**: `learning/BEYOND_LLM_CONCEPTS.md`
- **Complete Checklist**: `learning/COMPLETE_LEARNING_CHECKLIST.md`
- **Code Examples**: `learning/AI_ML_CODE_BRIDGE.md`
- **Implementation**: Check `src/` folder in project

---

**Print this, keep it handy, reference constantly.**

**Total concepts**: 10 (AI/ML fundamentals + 6 additional)  
**Total time to implement**: 30-50 hours  
**Result**: Production-ready AI resume screening system

**Created**: December 2025  
**Version**: 1.0  
**Print-friendly**: Yes (save as PDF)
