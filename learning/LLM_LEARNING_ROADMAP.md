# LLM Learning Roadmap for Resume Screening Project

A structured path to master LLM concepts in the resume_screening codebase through theory + hands-on practice.

---

## Prerequisites (Before Starting)

You should be comfortable with:
- ✅ Python basics (functions, dataclasses, error handling)
- ✅ JSON format (arrays, objects, nesting)
- ✅ REST APIs (understand GET/POST requests conceptually)
- ✅ File I/O (reading/writing text files)

**Quick review needed?**
```bash
# Test Python knowledge
python -c "import json; d = {'name': 'test', 'age': 30}; print(json.dumps(d))"
```

---

## Learning Path (Recommended Order)

### Level 1: Foundations (Days 1-2)

#### 1.1 Understand What an LLM Is
**Goal**: Grasp that LLMs predict text token-by-token.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 1 (Foundational Concepts)

**Hands-on**:
1. Read the `GrokLLMClient` class definition in `src/llm_integration.py` (lines 1-40)
2. Identify: What does `demo_mode=True` do?
3. Answer: It skips API calls and returns mock data (for free testing)

**Quiz**: What are 3 properties of LLMs? (Hint: Stateless, Probabilistic, Token-based)

---

#### 1.2 Understand Prompts
**Goal**: Know why prompt quality matters.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 2 (Prompts & Prompt Engineering)

**Hands-on**:
1. Open `src/llm_integration.py`, find `extract_resume_content()` method (line ~65)
2. Read the prompt carefully
3. Rewrite it to be 20% longer by adding: `"If not mentioned, use empty string or 0"`
4. Test with `python -m src.main --demo`

**Before/After Comparison**:
```python
# BEFORE (in code)
prompt = f"""Extract structured information from this resume...
RESUME:
{resume_text}
Return ONLY valid JSON."""

# AFTER (your version)
prompt = f"""Extract structured information from this resume...
If a field is not found in the resume, use empty string or 0.
RESUME:
{resume_text}
Return ONLY valid JSON."""
```

---

#### 1.3 Understand Tokens
**Goal**: Know what tokens are and why they cost money.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 6 (Tokens & Context Windows)

**Hands-on**:
1. Count tokens in a sample resume:
```python
# In Python REPL
resume = "John Smith, Senior HR Specialist..."
tokens = len(resume.split()) * 1.3  # Rough estimate
print(f"Estimated tokens: {tokens}")  # Should be 300-1000
```

2. Check Grok pricing at `config/settings.py` (search "token")

**Quiz**: If a prompt has 2000 input tokens and 500 output tokens, how much does it cost with Grok? (Hint: $0.02/M input, $0.10/M output)

---

### Level 2: API Integration (Days 3-4)

#### 2.1 Understand API Authentication
**Goal**: Know how API keys work and why they're secret.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 3.3 (Authentication)

**Hands-on**:
1. Open `config/settings.py`
2. Look for `GROK_API_KEY` variable
3. Answer: Is it visible in the file? (Should be empty or commented out)
4. Create a `.env` file locally (NOT in git):
```
GROK_API_KEY=xai-your-actual-key-here
```

**Security Check**:
```bash
# Verify .gitignore prevents secrets
grep ".env" .gitignore  # Should exist
```

---

#### 2.2 Understand HTTP Responses
**Goal**: Know how to parse LLM API responses.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 4 (Response Parsing)

**Hands-on**:
1. Open `src/llm_integration.py`, find `_call_grok()` method (line ~230)
2. Find this code:
```python
result = response.json()
raw_text = result["choices"][0]["message"]["content"]
```
3. Understand: API returns nested JSON; we extract the actual text
4. Add a print statement to debug (only in demo mode):
```python
if self.demo_mode:
    logger.info(f"Mock response parsed: {parsed_data}")
```

**Exercise**: What happens if `result["choices"]` is empty? Write error handling.

---

#### 2.3 Understand Error Handling
**Goal**: Know why LLM calls can fail and how to recover.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 9 (Error Handling)

**Hands-on**:
1. Simulate an API failure:
```python
# In src/llm_integration.py, temporarily break the API call
response = self.client.post("/invalid_endpoint", json=...)  # Wrong endpoint
```
2. Run: `python -m src.main --demo`
3. Observe: Code should fall back to demo mode gracefully
4. Revert your change

**Quiz**: What is exponential backoff? Why use it?

---

### Level 3: Document Extraction (Days 5-6)

#### 3.1 Extract Position Description
**Goal**: See LLM extract structured data from unstructured text.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 5 (Document Extraction Workflow)

**Hands-on**:
1. Run extraction in demo mode:
```bash
python -m src.main --demo
```

2. Find output file: `output/position_summary_*.json`
3. Open and examine:
```json
{
  "competencies": [
    {
      "name": "Federal Hiring Knowledge",
      "description": "...",
      "examples": [...]
    }
  ],
  "keywords": ["CTAP", "ICTAP", "..."],
  ...
}
```

4. Question: Which fields did the LLM extract? Are they correct?

---

#### 3.2 Extract Resume
**Goal**: Parse a real resume into structured JSON.

**Hands-on**:
1. Create a new resume file:
```
# my_test_resume.txt
Jane Doe
jane@example.com
555-9999

2020-2024: HR Manager at ABC Company
- Led 10-person HR team
- Improved employee retention 15%
- Managed payroll and benefits

Education:
Master's in HR, George Washington University, 2020
```

2. Modify `src/main.py` to test this resume:
```python
# Around line 150, in run_demo_scenario():
resume_path = "my_test_resume.txt"  # Change from sample to your test
```

3. Run and check output for accuracy

---

#### 3.3 Debug Extraction Issues
**Goal**: Know how to troubleshoot when extraction fails.

**Hands-on**:
1. Create a broken resume (missing obvious fields):
```
Some random text here
No structured data
No contact info
```

2. Try to extract it. What happens?
3. Check logs:
```bash
# Run with verbose logging
python -m src.main --demo 2>&1 | grep -i "error"
```

4. Debug: Add to `src/document_processor.py`:
```python
if response.error:
    logger.error(f"Extraction failed: {response.error}")
    logger.error(f"Document was too short or malformed")
```

---

### Level 4: Advanced Prompt Engineering (Days 7-8)

#### 4.1 Add Constraints to Prompts
**Goal**: Reduce hallucinations by being very explicit.

**Reading**: `LLM_CONCEPTS_GUIDE.md` → Section 2.2 (Techniques)

**Hands-on**: Improve the position matching prompt
1. Find `match_resume_to_requirements()` in `src/llm_integration.py` (line ~120)
2. Current constraint: `"Do not infer; only use explicit text"`
3. Add 3 more constraints:
```python
prompt += """
ADDITIONAL CONSTRAINTS:
- Only rate based on explicitly stated experience, not inferred ability
- Rate 1-2 if competency is NOT mentioned; rate 3-5 only with clear evidence
- Always provide specific quotes as evidence
"""
```

4. Test in demo mode and verify output improves

---

#### 4.2 Test Prompt Variations
**Goal**: Scientifically compare prompt effectiveness.

**Hands-on**: A/B test two prompts
1. Create `test_prompts.py`:
```python
from src.llm_integration import GrokLLMClient
from config.settings import GROK_API_KEY, DEMO_MODE

client = GrokLLMClient(api_key=GROK_API_KEY, demo_mode=True)

# Prompt A: Current
prompt_a = """Extract resume info. Output as JSON: {resume_data}"""

# Prompt B: Better
prompt_b = """Extract resume info carefully. Output ONLY valid JSON.
Do not infer. Use these fields: {resume_data}. If not found, use empty."""

response_a = client._call_grok(prompt_a)
response_b = client._call_grok(prompt_b)

print("Prompt A confidence:", response_a.confidence)
print("Prompt B confidence:", response_b.confidence)
```

2. Run and compare results

---

#### 4.3 Add Few-Shot Examples
**Goal**: Improve accuracy by showing examples.

**Hands-on**: Modify position matching prompt
1. Find `match_resume_to_requirements()` again
2. Add examples of good/bad matches:
```python
prompt = f"""Compare resume against position. Rate competencies 1-5.

EXAMPLE:
Competency: "Communication"
Resume says: "Presented to 50+ stakeholders quarterly"
Rating: 4 (explicit evidence of communication)

Competency: "Leadership"
Resume says: "Worked on team projects"
Rating: 2 (implies but doesn't explicitly state leadership)

NOW rate this resume against these competencies:
{competencies_json}
"""
```

3. Test: Do results improve?

---

### Level 5: Extending the System (Days 9-10)

#### 5.1 Add a New LLM Method
**Goal**: Extend `GrokLLMClient` with a new capability.

**Exercise**: Extract CTAP/ICTAP eligibility

**Steps**:
1. Open `src/llm_integration.py`
2. Add new method after `verify_hiring_priority()`:
```python
def extract_ctap_eligibility(self, sf50_text: str) -> LLMResponse:
    """Check if applicant is CTAP-eligible"""
    prompt = f"""Extract CTAP eligibility info from SF-50. Output as JSON:
{{
    "surplus_reduction": boolean,
    "displaced_employee": boolean,
    "tenure_of_appointment": "string",
    "ctap_eligible": boolean,
    "reason": "string"
}}

SF-50:
{sf50_text}

Return ONLY valid JSON."""
    return self._call_grok(prompt)
```

3. Add to mock response in `_mock_response()`:
```python
if "ctap" in prompt_lower:
    return LLMResponse(
        raw_text='{"ctap_eligible": true, "reason": "Surplus reduction"}',
        parsed_data={"ctap_eligible": True},
        confidence=0.9
    )
```

4. Test:
```python
response = client.extract_ctap_eligibility(sf50_text)
print(response.parsed_data)
```

---

#### 5.2 Add Validation
**Goal**: Ensure extracted data is correct.

**Exercise**: Validate that competency ratings are 1-5

**Steps**:
1. In `src/qualification_matcher.py`, add after parsing response:
```python
for competency in response.parsed_data.get("competency_ratings", []):
    rating = competency.get("rating", 0)
    if not 1 <= rating <= 5:
        logger.error(f"Invalid rating {rating} for {competency['name']}")
        competency["rating"] = 3  # Default to middle
```

2. Test with invalid data:
```python
# Simulate bad LLM response
bad_response = """{"competency_ratings": [{"name": "Test", "rating": 10}]}"""
# Run validation
```

---

#### 5.3 Implement a Fallback
**Goal**: Handle LLM failures gracefully.

**Exercise**: Add keyword-based fallback for extraction

**Steps**:
1. In `src/document_processor.py`, modify `process_resume()`:
```python
def process_resume(self, doc: Document) -> Document:
    # Try LLM first
    response = self.llm_client.extract_resume_content(doc.content)
    
    if response.error:
        # Fallback: extract via keywords
        logger.warning("LLM extraction failed; using keyword fallback")
        doc.extracted_data = self._keyword_fallback(doc.content)
    else:
        doc.extracted_data = response.parsed_data
    
    return doc

def _keyword_fallback(self, text: str) -> Dict:
    """Extract data via simple keyword matching"""
    return {
        "skills": self._extract_keywords(text, ["Python", "HR", "Excel"]),
        "experience_years": self._estimate_years(text),
        # ...
    }
```

2. Implement helper methods

---

### Level 6: Production Readiness (Days 11-12)

#### 6.1 Switch to Real Grok API
**Goal**: Move from demo to production.

**Steps**:
1. Get API key from https://console.x.ai (requires credit card)
2. Set in `config/settings.py`:
```python
GROK_API_KEY = "xai-your-actual-key"
DEMO_MODE = False  # Enable production mode
```

3. Test a single extraction:
```bash
python -c "
from src.main import ResomeScreeningPilot
pilot = ResomeScreeningPilot(demo_mode=False)
# Try a small extraction
"
```

4. Monitor costs:
   - First 100 calls should cost < $0.01
   - Check X AI console for usage

---

#### 6.2 Add Monitoring & Logging
**Goal**: Track LLM behavior in production.

**Steps**:
1. Enhance logging in `src/llm_integration.py`:
```python
import logging
logger = logging.getLogger(__name__)

def _call_grok(self, prompt):
    logger.info(f"LLM call #{self.call_count}")
    logger.debug(f"Prompt length: {len(prompt)} chars")
    
    try:
        response = self.client.post(...)
        logger.info(f"Success: {len(response.text)} chars response")
    except Exception as e:
        logger.error(f"Failed: {e}")
        logger.error(f"Prompt: {prompt[:200]}...")  # First 200 chars
```

2. Write logs to file:
```python
logging.basicConfig(
    filename='logs/llm_calls.log',
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

3. Monitor:
```bash
# Watch logs in real-time
tail -f logs/llm_calls.log | grep ERROR
```

---

#### 6.3 Add Caching
**Goal**: Avoid re-extracting same document.

**Steps**:
1. Add cache to `GrokLLMClient`:
```python
from functools import lru_cache
import hashlib

class GrokLLMClient:
    def __init__(self, ...):
        self.cache = {}  # {prompt_hash: response}
    
    def _call_grok(self, prompt):
        # Check cache first
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()
        if prompt_hash in self.cache:
            logger.info(f"Cache hit for {prompt_hash}")
            return self.cache[prompt_hash]
        
        # Call API
        response = ...  # Normal flow
        
        # Store in cache
        self.cache[prompt_hash] = response
        return response
```

2. Benefits: Faster, cheaper, more reliable

---

## Capstone Project: Customize Scoring

### Your Task
Modify the CMS scoring rules to match your organization's specific requirements.

### Example: Weight Communication Higher
1. Open `src/cms_scoring_rules.py`
2. Find `COMPETENCY_WEIGHTS`:
```python
COMPETENCY_WEIGHTS = {
    "Attention to Detail": 0.20,
    "Customer Service": 0.15,
    "Oral Communication": 0.15,  # Current
    "Problem Solving": 0.20,
    "Federal Hiring Knowledge": 0.30
}
```

3. Change to:
```python
COMPETENCY_WEIGHTS = {
    "Attention to Detail": 0.15,      # Reduced
    "Customer Service": 0.10,         # Reduced
    "Oral Communication": 0.30,       # Increased (heavy weight)
    "Problem Solving": 0.15,          # Reduced
    "Federal Hiring Knowledge": 0.30  # Kept same
}
```

4. Verify weights sum to 1.0: `0.15 + 0.10 + 0.30 + 0.15 + 0.30 = 1.0` ✓

5. Test:
```bash
python -m src.main --demo
# Scores should reflect new weights
```

---

## Self-Assessment Checklist

After completing all levels, you should understand:

- ✅ What LLMs are and how they work
- ✅ Why prompt quality matters
- ✅ How to call REST APIs with authentication
- ✅ How to parse JSON responses
- ✅ How to handle API failures gracefully
- ✅ How to extract structured data from unstructured documents
- ✅ How to validate LLM outputs
- ✅ How to optimize prompts with constraints and examples
- ✅ How to extend the system with new capabilities
- ✅ How to switch between demo and production modes
- ✅ How to monitor and troubleshoot LLM issues
- ✅ How to customize scoring rules

**Quiz**: Can you answer these without looking at the guide?
1. What's the difference between `temperature=0.1` and `temperature=0.9`?
2. How many tokens does "Hello world" use?
3. What does "context window" mean?
4. Why do we use JSON for LLM outputs?
5. What's exponential backoff?

---

## Next Steps After Mastery

Once you're comfortable with LLM concepts:

1. **Add new document types**: Extract from SF-15 (Veterans Preference form)
2. **Implement bias detection**: Check for age/gender bias in scoring
3. **Build multi-turn prompts**: Use conversation history for better context
4. **Optimize prompts**: A/B test variations and measure accuracy
5. **Integrate with ChatGPT/Claude**: Make system work with multiple LLM providers
6. **Deploy to production**: Set up cloud infrastructure and monitoring

---

## Resources for Continued Learning

**Official Docs**:
- [Grok API Documentation](https://console.x.ai/docs)
- [OpenAI Prompt Engineering](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic Claude](https://docs.anthropic.com/)

**YouTube Channels**:
- Andrej Karpathy (LLM fundamentals)
- Jeremy Howard (Practical AI)

**Papers**:
- "Attention is All You Need" (Vaswani et al.)
- "Language Models are Unsupervised Multitask Learners" (Radford et al.)

---

**Created**: December 2025  
**Version**: 1.0  
**Status**: Ready to learn!
