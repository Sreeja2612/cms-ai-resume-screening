# LLM Concepts & Learning Guide for Resume Screening Pilot

This guide explains all LLM (Large Language Model) concepts and patterns used in the `resume_screening` project. Use this to understand how to read, modify, and extend the AI-powered components.

---

## 1. Foundational Concepts

### 1.1 What is an LLM?
**Definition**: A Large Language Model (LLM) is a neural network trained on vast amounts of text data to predict and generate human-like text.

**In this project**: We use **Grok 2** (X AI's model) to extract data from documents, match candidates to positions, and generate reports.

**Key properties**:
- **Stateless**: Each call to an LLM is independent (no memory of past conversations)
- **Probabilistic**: Outputs are predictions, not deterministic
- **Pattern-based**: Recognizes patterns from training data
- **Token-based**: Text is split into "tokens" (~4 characters) for processing

**Example in code** (`src/llm_integration.py`):
```python
class GrokLLMClient:
    def __init__(self, api_key: str, model: str = "grok-2", demo_mode: bool = False):
        # `grok-2` is the model name
        # `api_key` authenticates with X AI's servers
        # `demo_mode` skips API calls for testing
```

---

## 2. Prompts & Prompt Engineering

### 2.1 What is a Prompt?
**Definition**: A prompt is text you send to an LLM to tell it what to do. It includes instructions, context, and expected output format.

**Structure**: (Instruction) + (Context/Data) + (Output Format)

**Bad prompt**:
```
Extract the resume.
```

**Good prompt** (from `src/llm_integration.py`):
```python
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
```

**Why the good prompt is better**:
- ✅ Specifies exact output format (JSON structure)
- ✅ Provides example JSON template
- ✅ Includes the data to process
- ✅ States constraint: "Return ONLY valid JSON"

### 2.2 Prompt Engineering Techniques Used in This Project

#### A. **Few-Shot Prompting** (Giving Examples)
Not heavily used here, but example structure:
```python
# "Here's an example: If resume says 'X', it means Y"
```

#### B. **Chain-of-Thought** (Tell LLM to Explain)
Used indirectly via structured output:
```python
prompt = f"""... rate the candidate on each competency on a 1-5 scale.
IMPORTANT: Do not infer; only use explicit text from the resume. 
If something is not explicitly stated, rate it lower.
..."""
```

#### C. **Structured Output (JSON)** ⭐ **Most Important Here**
Every prompt in this project specifies JSON format:
```python
prompt = f"""...Output as JSON:
{{"field1": "type", "field2": number}}
RESUME: {resume_text}
Return ONLY valid JSON."""
```

**Why?** 
- LLMs generate text; JSON structure lets us **parse** it reliably
- Enables downstream code to use extracted data predictably

#### D. **Role-Based Prompting**
Used in position matching:
```python
prompt = f"""Compare this resume against the position requirements. 
Rate the candidate on each competency on a 1-5 scale."""
# Implicitly: "You are an HR expert evaluating a resume"
```

### 2.3 Key Prompt Principles from This Project

| Principle | Example | Why |
|-----------|---------|-----|
| **Be Explicit** | "Return ONLY valid JSON" | Prevents LLM from adding explanations |
| **Provide Format** | JSON template structure | Ensures parseable output |
| **Add Constraints** | "Do not infer; only use explicit text" | Reduces hallucinations |
| **Include Data** | `{resume_text}` | LLM needs context to process |
| **Use Sections** | `RESUME:`, `POSITION:` | Clear boundaries improve parsing |

---

## 3. API Integration

### 3.1 REST API Basics
**What**: HTTP requests to a remote server that runs the LLM.

**HTTP Methods Used**:
- **POST**: Send prompt to LLM, get response

**Flow in this project**:
```
Client (your code) 
  → POST /chat/completions 
  → Grok API Server 
  → LLM processes prompt 
  → Returns JSON response
```

### 3.2 The Grok API Call in Detail

**Code location**: `src/llm_integration.py`, method `_call_grok()`

```python
response = self.client.post(
    "/chat/completions",  # Endpoint (what to call)
    json={
        "model": self.model,           # Which model: "grok-2"
        "messages": [{"role": "user", "content": prompt}],  # Prompt
        "temperature": 0.3,            # Randomness (0-1, lower = more consistent)
        "max_tokens": 4096             # Max response length (in tokens)
    }
)
```

**Parameters explained**:

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `model` | `"grok-2"` | Use Grok 2 model |
| `messages` | List | Conversation format (role + content) |
| `temperature` | `0.3` | Low = predictable, High = creative. 0.3 is good for structured extraction |
| `max_tokens` | `4096` | ~15,000 characters max per response |

**Why `temperature=0.3`?**
- Resume extraction should be consistent, not creative
- Temperature 0 = always same output (not recommended; too rigid)
- Temperature 0.3 = slightly variable but mostly deterministic
- Temperature 1.0 = creative (good for story writing, bad for data extraction)

### 3.3 Authentication

```python
headers={"Authorization": f"Bearer {api_key}"}
```

**What**: API key proves you paid for the service and authenticates your request.

**Where to get**: `config/settings.py`
```python
GROK_API_KEY = "xai-..."  # From X AI console
```

**Security**: Never commit this to GitHub. Use environment variables.

---

## 4. Response Parsing & JSON Handling

### 4.1 The API Response Structure

**Raw API Response**:
```json
{
  "choices": [
    {
      "message": {
        "content": "{\"candidate_name\": \"John Smith\", \"email\": \"...\"}"
      }
    }
  ]
}
```

**Code to extract**:
```python
result = response.json()                      # Parse HTTP response
raw_text = result["choices"][0]["message"]["content"]  # Extract text
parsed_data = self._parse_json_response(raw_text)      # Parse JSON
```

### 4.2 JSON Parsing with Fallbacks

**Method**: `_parse_json_response()` in `src/llm_integration.py`

```python
def _parse_json_response(self, text: str) -> Dict:
    """Try to extract and parse JSON from LLM response"""
    try:
        # Attempt 1: Direct parse
        return json.loads(text)
    except json.JSONDecodeError:
        # Attempt 2: Extract JSON from text
        # (LLM sometimes adds explanations before/after JSON)
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except Exception:
        return {}
```

**Why multiple attempts?**
- LLMs sometimes return: `"Here's the result: {json_content}"`
- Regex extracts just the JSON part
- Fallback to empty dict if all fail

### 4.3 LLMResponse Dataclass

```python
@dataclass
class LLMResponse:
    """Structured response from LLM"""
    raw_text: str                    # Original text from API
    parsed_data: Optional[Dict[str, Any]] = None  # Parsed JSON
    error: Optional[str] = None      # Error message if failed
    confidence: float = 1.0          # How confident are we (0-1)
```

**Usage**:
```python
response = self.llm_client.extract_position_requirements(position_text)
if response.error:
    print(f"Extraction failed: {response.error}")
else:
    competencies = response.parsed_data["competencies"]
```

---

## 5. Document Extraction Workflow

### 5.1 The Complete Flow

```
Raw Document (TXT/PDF)
  ↓ [load_document()]
Document Object + Raw Text
  ↓ [extract_position_requirements() / extract_resume_content()]
LLM Prompt
  ↓ [API Call]
JSON Response
  ↓ [_parse_json_response()]
Extracted Data Dict
  ↓ [Document.extracted_data]
Ready for downstream processing
```

### 5.2 Example: Extracting Resume

**Input**: Raw resume text
```
John Smith
Email: john@example.com
Phone: 555-1234

2019-2023: Senior HR Specialist at XYZ Corp
- Managed 50+ employee relations cases
- Trained 10 new HR staff
- Achieved 95% employee satisfaction

Education:
Bachelor of Science in HR, University of Maryland, 2019
```

**Prompt sent to LLM**:
```python
prompt = f"""Extract structured information from this resume. Output as JSON:
{{"candidate_name": "string", "email": "string", ...}}
RESUME:
{raw_resume_text}
Return ONLY valid JSON."""
```

**JSON Response from LLM**:
```json
{
  "candidate_name": "John Smith",
  "email": "john@example.com",
  "phone": "555-1234",
  "years_total_experience": 4,
  "experience": [
    {
      "job_title": "Senior HR Specialist",
      "employer": "XYZ Corp",
      "duration_years": 4,
      "key_duties": ["Managed 50+ employee relations cases", "Trained 10 new HR staff"]
    }
  ],
  "education": [
    {
      "degree": "Bachelor of Science in HR",
      "institution": "University of Maryland",
      "graduation_year": 2019
    }
  ],
  "skills": []
}
```

**Stored in**: `Document.extracted_data`

---

## 6. Tokens & Context Windows

### 6.1 What are Tokens?

**Definition**: Text is broken into tokens. 1 token ≈ 4 characters.

**Examples**:
- `"hello"` = 1 token
- `"hello world"` = 2 tokens
- `"resume screening"` = 2 tokens
- `{"json": "key"}` = 5 tokens

### 6.2 Context Window

**Definition**: Max tokens LLM can process in one call.

**Grok 2 limit**: 128K tokens (~500K characters)

**In this project**: We cap at `max_tokens=4096` for responses (not context):
```python
"max_tokens": 4096  # Response limit, not input limit
```

**Why limit responses?**
- Saves API costs (you pay per token)
- Resume extraction doesn't need 4096 tokens

### 6.3 Token Counting Example

For a resume:
```
Typical resume: ~1000-2000 tokens
Position description: ~500-1000 tokens
Prompt template: ~300 tokens
Total per call: ~2000-3500 tokens
```

**Good practice**: Add token estimation before API calls:
```python
estimated_tokens = len(resume_text.split()) * 1.3  # Rough estimate
if estimated_tokens > 100000:
    print("Warning: Document too large for Grok context window")
```

---

## 7. Demo Mode vs. Production Mode

### 7.1 Demo Mode (No API Calls)

**When**: During development, testing, or when API key unavailable.

**How**: `demo_mode=True` in `src/llm_integration.py`

```python
def _call_grok(self, prompt: str, max_retries: int = 3) -> LLMResponse:
    if self.demo_mode:
        return self._mock_response(prompt)  # Use mock instead of API
```

**Method `_mock_response()`**: Generates realistic fake JSON based on prompt intent.

**Example**:
```python
def _mock_response(self, prompt: str) -> LLMResponse:
    # Check what the prompt is asking for
    if "extract_position_requirements" in prompt.lower() or "competencies" in prompt_lower:
        # Return mock position requirements
        return LLMResponse(
            raw_text='{"competencies": [...]}',
            parsed_data={"competencies": [...]},
            confidence=0.8
        )
```

**Enable/disable**: `config/settings.py`
```python
DEMO_MODE = True  # Change to False for production
```

### 7.2 Production Mode (Real API Calls)

**Prerequisites**:
1. `GROK_API_KEY` set in `config/settings.py`
2. `httpx` library installed
3. Internet connection
4. API quota remaining

**Retry Logic**:
```python
def _call_grok(self, prompt: str, max_retries: int = 3) -> LLMResponse:
    for attempt in range(max_retries):
        try:
            response = self.client.post(...)  # Real API call
            # ... process response ...
        except Exception as e:
            if attempt == max_retries - 1:
                return LLMResponse(error=f"Failed after {max_retries} attempts")
            time.sleep(2 ** attempt)  # Exponential backoff
```

**Exponential backoff**: Wait 1s, then 2s, then 4s between retries.

---

## 8. Key Data Structures

### 8.1 ApplicantProfile

```python
@dataclass
class ApplicantProfile:
    """Aggregates all applicant data"""
    applicant_id: str
    name: str
    resume_data: Optional[Dict] = None      # Extracted resume JSON
    sf50_data: Optional[Dict] = None        # Federal employment form
    dd214_data: Optional[Dict] = None       # Military discharge
    # ...
```

### 8.2 PositionProfile

```python
@dataclass
class PositionProfile:
    """Aggregates position requirements"""
    position_id: str
    title: str
    competencies: List[Dict]  # [{"name": "...", "description": "..."}]
    keywords: List[str]
    minimum_qualifications: Dict
    # ...
```

### 8.3 QualificationAssessment

```python
@dataclass
class QualificationAssessment:
    """Result of matching candidate to position"""
    applicant_id: str
    position_id: str
    overall_score: float          # 0-100
    status: QualificationStatus   # Qualified / Not Qualified
    competency_ratings: List[CompetencyRating]  # Detailed ratings
    recommendation: str
```

---

## 9. Error Handling & Robustness

### 9.1 Common Failures in LLM Workflows

| Failure | Cause | Solution |
|---------|-------|----------|
| **Invalid JSON** | LLM adds text before/after JSON | Use regex to extract JSON block |
| **Missing Fields** | LLM response incomplete | Check field existence, provide defaults |
| **API Timeout** | Network slow or overloaded | Retry with exponential backoff |
| **Invalid API Key** | Wrong or expired key | Check `config/settings.py` |
| **Rate Limiting** | Too many requests too fast | Add delays between calls |

### 9.2 Fallback Strategies in Code

**Strategy 1: Keyword Matching Fallback** (if LLM fails)
```python
def _assess_with_keyword_matching(self, resume_data, requirements):
    """Fall back to simple keyword matching if LLM unavailable"""
    score = 0
    for keyword in requirements.get("keywords", []):
        if keyword.lower() in resume_data_text.lower():
            score += 10  # Simple scoring
    return score
```

**Strategy 2: Graceful Degradation**
```python
if response.error:
    assessment.recommendation = "Cannot assess: LLM unavailable"
    assessment.status = QualificationStatus.REQUIRES_REVIEW
    return assessment
```

---

## 10. Modifying & Extending LLM Components

### 10.1 Adding a New Extraction Task

**Example**: Extract preferred locations from resume

**Step 1**: Add method to `GrokLLMClient`
```python
def extract_location_preferences(self, resume_text: str) -> LLMResponse:
    """Extract preferred locations/remote work status"""
    prompt = f"""Extract location preferences from resume. Output as JSON:
{{
    "preferred_locations": ["string"],
    "remote_ok": boolean,
    "willing_to_relocate": boolean
}}

RESUME:
{resume_text}

Return ONLY valid JSON."""
    return self._call_grok(prompt)
```

**Step 2**: Call in document processor or main workflow
```python
location_response = self.llm_client.extract_location_preferences(resume_text)
applicant.location_preferences = location_response.parsed_data
```

**Step 3**: Add mock response (demo mode)
```python
if "location" in prompt_lower:
    return LLMResponse(
        raw_text='{"preferred_locations": ["Washington DC", "New York"], "remote_ok": true}',
        parsed_data={...},
        confidence=0.8
    )
```

### 10.2 Changing a Prompt

**Good practices**:
1. **Test with demo mode first**
   ```python
   DEMO_MODE = True  # In config/settings.py
   ```

2. **Validate output format**
   ```python
   if "competencies" not in response.parsed_data:
       logger.error("Expected 'competencies' field missing")
   ```

3. **Add constraints to reduce hallucinations**
   ```python
   "Do not infer; only use explicit text from the resume"
   ```

4. **Provide examples if possible**
   ```python
   "Example: If resume says 'managed team of 5', rate Communication 4/5"
   ```

### 10.3 Switching LLM Providers

**Current**: Grok 2 via X AI

**To switch to OpenAI ChatGPT**:

1. Create new class `OpenAIClient`:
```python
class OpenAIClient:
    def __init__(self, api_key):
        import openai
        openai.api_key = api_key
    
    def extract_position_requirements(self, position_text):
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )
        return LLMResponse(raw_text=response.choices[0].message.content)
```

2. Update `config/settings.py` to choose provider
3. Update `src/llm_integration.py` factory function

---

## 11. Cost Considerations

### 11.1 Token Pricing (Typical)

| Provider | Input (per M tokens) | Output (per M tokens) |
|----------|---------------------|----------------------|
| **Grok 2** | $0.02 | $0.10 |
| **GPT-4** | $0.03 | $0.06 |
| **Claude 3.5** | $0.003 | $0.015 |

### 11.2 Cost Example: 100 Resumes

```
Per resume:
  - Resume extraction: 2000 input tokens + 300 output = $0.00004
  - Position matching: 2500 input + 200 output = $0.00003
  Total per resume: ~$0.00007

For 100 resumes: $0.007 (less than 1 cent!)
```

**Cost optimization**:
- Use `max_tokens=1000` instead of 4096 (cheaper)
- Batch similar requests (reuse prompts)
- Use demo mode for development (free)
- Cache extracted data (don't re-extract)

---

## 12. Learning Exercises

### Exercise 1: Add Constraint to Prevent Hallucination
**Task**: Modify the position extraction prompt to require exactly 5 competencies.

**File**: `src/llm_integration.py`, method `extract_position_requirements()`

**Hint**: Add line: `"Extract EXACTLY 5 competencies. If fewer than 5, mark missing."`

---

### Exercise 2: Create a New Mock Response
**Task**: Add mock response for falsification detection.

**File**: `src/llm_integration.py`, method `_mock_response()`

**Hint**:
```python
if "falsification" in prompt_lower or "risk" in prompt_lower:
    return LLMResponse(
        raw_text='{"risk_level": "low", "red_flags": []}',
        parsed_data={"risk_level": "low", "red_flags": []},
        confidence=0.8
    )
```

---

### Exercise 3: Switch to Production Mode
**Task**: Replace demo mode with real Grok API.

**Steps**:
1. Get API key from X AI (https://console.x.ai)
2. Set in `config/settings.py`: `GROK_API_KEY = "your_key_here"`
3. Change `DEMO_MODE = False`
4. Run: `python -m src.main --demo` (should use real API)

---

### Exercise 4: Add Error Logging
**Task**: Add detailed logging to track LLM failures.

**File**: `src/llm_integration.py`

**Hint**:
```python
except Exception as e:
    logger.error(f"LLM call failed: {e}")
    logger.error(f"Prompt was: {prompt[:500]}...")  # First 500 chars
```

---

## 13. Troubleshooting Guide

### Problem: "Invalid JSON" errors

**Diagnosis**:
```python
response = llm_client.extract_resume_content(resume_text)
print(f"Raw text: {response.raw_text}")  # See what LLM returned
print(f"Parsed: {response.parsed_data}")  # See if parsed correctly
```

**Solution**: Add quotes around field names or escape special characters.

---

### Problem: LLM Returns Incomplete Data

**Example**: Missing "skills" field

**Solution 1**: Tighten prompt
```python
"Ensure all fields are present. Include empty arrays if not found: {\"skills\": []}"
```

**Solution 2**: Provide defaults in code
```python
skills = response.parsed_data.get("skills", [])  # Returns [] if missing
```

---

### Problem: Different Results Each Run

**Cause**: `temperature=0.3` adds randomness

**Solution 1**: Lower temperature for consistency
```python
"temperature": 0.1,  # More consistent
```

**Solution 2**: Set seed (if supported)
```python
"seed": 42  # Reproducible results
```

---

## 14. Summary: Key Takeaways

| Concept | What It Is | Why It Matters |
|---------|-----------|----------------|
| **Prompt** | Instructions to LLM | Good prompts = better outputs |
| **Tokens** | Text units (~4 chars) | Determines cost and speed |
| **Context Window** | Max tokens per request | Limits document size |
| **Temperature** | Randomness (0-1) | 0.3 good for extraction |
| **JSON Output** | Structured response | Enables reliable parsing |
| **API Key** | Authentication credential | Proves payment/access |
| **Demo Mode** | Fake LLM responses | For testing without costs |
| **Error Handling** | Fallback strategies | Makes system robust |

---

## 15. Further Learning Resources

### External Resources
- [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic Claude Prompt Guide](https://docs.anthropic.com/claude/docs)
- [Grok API Docs](https://console.x.ai/docs)
- [Tokens Explained (OpenAI)](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them)

### In This Project
- **Core LLM code**: `src/llm_integration.py`
- **Usage examples**: `src/main.py`, `src/document_processor.py`
- **Config**: `config/settings.py`
- **Mock examples**: Look for `_mock_response()` method

---

**Last Updated**: December 2025  
**Project**: CMS AI Resume Screening Pilot v0.2.0
