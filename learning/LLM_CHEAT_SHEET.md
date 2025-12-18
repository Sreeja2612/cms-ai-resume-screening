# LLM Quick Reference Cheat Sheet

Ultra-condensed LLM concepts for the resume_screening project. Print this out!

---

## 1. Core Concepts (30 seconds)

| Term | What It Is | Example |
|------|-----------|---------|
| **LLM** | AI model that predicts text | Grok, ChatGPT, Claude |
| **Prompt** | Instructions you give LLM | "Extract resume data as JSON" |
| **Token** | Unit of text (~4 chars) | "hello" = 1 token |
| **API** | Service that runs LLM | X AI API at api.x.ai/v1 |
| **JSON** | Structured response format | `{"name": "John", "age": 30}` |
| **Temperature** | Randomness (0-1) | 0.3 = predictable, 1.0 = creative |

---

## 2. How It Works (60 seconds)

```
1. Write Prompt
   ↓
2. Send to LLM API via HTTP POST
   ↓
3. LLM generates response (text)
   ↓
4. Parse response (extract JSON)
   ↓
5. Use extracted data in code
```

---

## 3. Code Patterns in This Project

### Pattern 1: Extract Data from Document
```python
# In src/llm_integration.py
prompt = f"""Extract data from this document. Output JSON:
{{"field1": "type", "field2": number}}
DOCUMENT:
{document_text}
Return ONLY valid JSON."""

response = self._call_grok(prompt)
data = response.parsed_data  # Use the extracted data
```

### Pattern 2: Handle Errors
```python
if response.error:
    logger.error(f"Extraction failed: {response.error}")
    # Fallback to demo mode or default values
else:
    data = response.parsed_data
```

### Pattern 3: Check Confidence
```python
if response.confidence < 0.7:
    logger.warning("Low confidence extraction")
    # Mark for manual review
```

---

## 4. File Locations

| What You Need | File | Line |
|---------------|------|------|
| LLM client class | `src/llm_integration.py` | 1-50 |
| Extract methods | `src/llm_integration.py` | 60-200 |
| API call code | `src/llm_integration.py` | 230-270 |
| Mock responses | `src/llm_integration.py` | 270-350 |
| Document processing | `src/document_processor.py` | 1-150 |
| Config settings | `config/settings.py` | All |
| Main orchestrator | `src/main.py` | 1-100 |

---

## 5. Common Prompts

### Extract Position Requirements
```python
prompt = f"""Extract from job description. Output JSON:
{{"competencies": [{{"name": "str", "examples": ["str"]}}],
  "keywords": ["str"], "min_experience_years": number}}
JOB DESCRIPTION: {text}
Return ONLY valid JSON."""
```

### Extract Resume
```python
prompt = f"""Extract from resume. Output JSON:
{{"name": "str", "email": "str", "years_experience": number,
  "skills": ["str"], "experience": [{{"title": "str", "years": number}}]}}
RESUME: {text}
Return ONLY valid JSON."""
```

### Match Resume to Position
```python
prompt = f"""Rate candidate on competencies 1-5 scale.
Competencies: {competencies_json}
Resume: {resume_text}
Output JSON with ratings and evidence."""
```

---

## 6. Debug Checklist

### LLM Output Issues?
- [ ] Is `DEMO_MODE=True` or False? (Check `config/settings.py`)
- [ ] Does JSON have all required fields? (Check prompt)
- [ ] Is confidence low? (< 0.7)
- [ ] Try lowering temperature: `temperature: 0.1`
- [ ] Add constraint: "Return ONLY valid JSON"

### API Errors?
- [ ] Is API key valid? (Check `config/settings.py`)
- [ ] Is internet connection working?
- [ ] Is rate limit exceeded? (Wait, then retry)
- [ ] Is prompt too long? (Limit to context window)

### Parsing Errors?
- [ ] Use `response.raw_text` to see raw output
- [ ] Check for text before/after JSON: `{...}`
- [ ] Verify JSON is valid at jsonlint.com
- [ ] Add fallback: `parsed_data.get("field", default_value)`

---

## 7. API Call Structure

```python
# Request
{
  "model": "grok-2",  # Which model
  "messages": [{
    "role": "user",
    "content": prompt  # Your instructions + data
  }],
  "temperature": 0.3,    # Randomness
  "max_tokens": 4096     # Response limit
}

# Response
{
  "choices": [{
    "message": {
      "content": "JSON or text response"
    }
  }]
}

# Extract response:
result = response.json()
text = result["choices"][0]["message"]["content"]
json_data = json.loads(text)  # Parse JSON
```

---

## 8. Key Settings (config/settings.py)

```python
DEMO_MODE = True                      # Use fake LLM (free)
GROK_API_KEY = "xai-..."             # Real API key
GROK_MODEL = "grok-2"                # Which model to use
QUALIFICATION_SCORE_THRESHOLD = 70   # Min score = qualified
COMPETENCY_WEIGHTS = {               # Scoring weights
    "Communication": 0.30,
    ...
}
```

---

## 9. Tokens & Costs

```
1 token ≈ 4 characters

Grok pricing:
  Input: $0.02 per 1M tokens (~4M chars)
  Output: $0.10 per 1M tokens (~4M chars)

Cost example:
  Resume extraction (2000 input + 300 output tokens)
  = (2000 * 0.02 + 300 * 0.10) / 1M = $0.00004
  = 100 resumes = $0.004 (less than 1 cent)
```

---

## 10. Testing Checklist

- [ ] Run `python -m src.main --demo` successfully?
- [ ] Check `output/` folder has reports?
- [ ] Open JSON report, verify structure?
- [ ] Modify prompt, test again?
- [ ] Try with your own resume?
- [ ] Get real API key and test production mode?

---

## 11. Common Modifications

### Change LLM Model
```python
# In config/settings.py
GROK_MODEL = "grok-2"  # Change this
# But verify endpoints are same (may differ by provider)
```

### Add a Constraint to Prompt
```python
prompt += """
CONSTRAINT: Do not infer; only use explicit text.
If field not mentioned, rate as 1/5."""
```

### Lower Temperature for Consistency
```python
# In src/llm_integration.py, line 250
"temperature": 0.1,  # Lower = more deterministic
```

### Add Validation
```python
if not 1 <= rating <= 5:
    rating = 3  # Default to middle
```

---

## 12. Prompt Writing Tips

✅ **DO**:
- Specify output format (JSON template)
- Add constraints ("do not infer", "only explicit")
- Provide examples (few-shot)
- Keep prompts concise
- Test with demo mode first

❌ **DON'T**:
- Assume LLM knows context (state it)
- Accept partial responses (demand complete)
- Use ambiguous instructions ("analyze carefully")
- Trust LLM without validation
- Skip error handling

---

## 13. Files to Read (In Order)

1. **Quick start**: This cheat sheet (you are here)
2. **Concepts**: `LLM_CONCEPTS_GUIDE.md` (15 min)
3. **Code**: `src/llm_integration.py` (30 min)
4. **Learning**: `LLM_LEARNING_ROADMAP.md` (hands-on)

---

## 14. Key Methods

```python
# Create client
client = GrokLLMClient(api_key="xai-...", demo_mode=False)

# Extract position requirements
response = client.extract_position_requirements(position_text)
competencies = response.parsed_data["competencies"]

# Extract resume
response = client.extract_resume_content(resume_text)
years_exp = response.parsed_data["years_total_experience"]

# Match candidate
response = client.match_resume_to_requirements(
    resume_data, requirements, position_text
)
score = response.parsed_data["overall_qualification_score"]

# Handle error
if response.error:
    print(f"Failed: {response.error}")
else:
    print(f"Success: confidence={response.confidence}")
```

---

## 15. One-Liner Explanations

- **LLM**: Statistical model predicting text based on patterns in training data
- **Prompt**: Text you send to LLM to tell it what to do
- **Token**: Smallest unit LLMs process; ~4 characters each
- **API**: Remote service that runs LLM; you call it via HTTP
- **JSON**: Format for structured data that's easy to parse
- **Temperature**: Control knob for randomness (0=deterministic, 1=creative)
- **Context Window**: Max amount of text LLM can see at once
- **Hallucination**: LLM making up false information
- **Prompt Engineering**: Art of writing good prompts
- **Few-Shot**: Showing examples to improve LLM accuracy

---

## 16. Quick Decision Tree

**"I want to..."**

→ "...understand how it works" = Read `LLM_CONCEPTS_GUIDE.md`

→ "...modify a prompt" = Edit `src/llm_integration.py`, test with demo mode

→ "...add a new task" = Create new method in `GrokLLMClient`, add mock response

→ "...use real API" = Get key from x.ai, set `GROK_API_KEY`, set `DEMO_MODE=False`

→ "...debug an error" = Check this cheat sheet section 6, then `LLM_CONCEPTS_GUIDE.md` section 13

→ "...learn systematically" = Follow `LLM_LEARNING_ROADMAP.md` Levels 1-6

---

**Keep this handy!** Print or bookmark for quick reference.

**Last Updated**: December 2025  
**Project**: CMS AI Resume Screening Pilot
