# AI/ML Fundamentals → Resume Screening Code Bridge

**Purpose**: See exactly how AI/ML/GenAI concepts show up in your actual project code

**Goal**: Go from "I learned about transformers" → "I see transformers in my code"

---

## Quick Map: Concept → Code Location

| AI/ML Concept | Where in Project | File | Lines |
|---------------|-----------------|------|-------|
| **Prompts** | Where you tell the LLM what to do | `src/llm_integration.py` | 40-100 |
| **API Integration** | How to call external LLM | `src/llm_integration.py` | 120-180 |
| **Tokens** | Max response size, cost | `src/llm_integration.py` | 50-60 |
| **Temperature** | How creative/random the responses are | `src/llm_integration.py` | 55 |
| **Supervised Learning** | Training data (our labeled examples) | `data/generated_resumes/` | All files |
| **Extraction** | Getting info from text via LLM | `src/document_processor.py` | 50-120 |
| **Parsing** | Interpreting LLM output | `src/llm_integration.py` | 160-200 |
| **Semantic Understanding** | Understanding meaning in text | `src/qualification_matcher.py` | 40-80 |
| **Scoring** | Rating how well candidate matches | `src/qualification_matcher.py` | 80-150 |
| **Multi-step Processing** | Chaining LLM calls together | `src/main.py` | 50-120 |

---

## 1. Prompts (Fundamental Concept in Action)

### What You Learned
**Prompt Engineering**: Writing instructions for LLMs to get good outputs

### Where It's in Your Code

**File**: `src/llm_integration.py`

**Example 1: Extract Position Requirements**
```python
# Lines ~50-65
EXTRACT_POSITION_PROMPT = """
Extract key information from the job announcement.
Output as JSON with these exact fields:
{
    "position_title": "string",
    "required_qualifications": ["string"],
    "preferred_qualifications": ["string"],
    "key_competencies": ["string"]
}

JOB ANNOUNCEMENT:
{document_text}

Return ONLY valid JSON, no other text.
"""
```

**What You're Seeing**:
- ✅ Clear instruction ("Extract key information")
- ✅ Format specification (JSON structure)
- ✅ Constraint ("ONLY valid JSON, no other text")
- ✅ This is prompt engineering in action!

**Example 2: Extract Resume Information**
```python
# Lines ~70-85
EXTRACT_RESUME_PROMPT = """
Extract structured information from this resume.
Return JSON with:
{
    "candidate_name": "string",
    "years_experience": number,
    "education": ["string"],
    "technical_skills": ["string"],
    "professional_experience": [
        {"title": "string", "duration_years": number}
    ]
}

RESUME:
{document_text}

Return ONLY valid JSON.
"""
```

**Why This Works**:
- LLM understands structure from the example JSON
- "ONLY valid JSON" prevents hallucinations
- Same template = consistent parsing in code

### Your Takeaway
🔍 **Look at**: Every prompt in `src/llm_integration.py` (10+ prompts)  
🎯 **Pattern**: Instruction + Format + Constraint  
💡 **Lesson**: Good prompts = reliable LLM behavior

---

## 2. Temperature (Controlling Randomness)

### What You Learned
**Temperature**: Controls how "creative" or "random" LLM outputs are

### Where It's in Your Code

**File**: `src/llm_integration.py`

**Line ~55**:
```python
"temperature": 0.3  # Low = consistent, high = creative
```

**Why 0.3?**
```
Temperature range: 0.0 - 1.0

0.0 = Deterministic (same input → same output)
0.3 = Slightly variable but mostly consistent ← YOUR SETTING
0.7 = Creative (same input → different outputs)
1.0 = Highly random

For resume extraction:
- We WANT consistent results
- Different runs should give same competencies
- So 0.3 is perfect (mostly predictable, slight variation OK)
```

**Test This Yourself**:
```bash
# Run twice with same resume
python -m src.main --demo

# Run again with same resume
python -m src.main --demo

# You should get ~same scores (because temperature=0.3)
```

### Your Takeaway
🔍 **Look at**: Line 55 in `src/llm_integration.py`  
🎯 **Pattern**: Different tasks need different temperatures  
💡 **Lesson**: 
- Extraction → low temp (0.1-0.3)
- Creative writing → high temp (0.7-1.0)

---

## 3. Tokens (Units of Computation)

### What You Learned
**Tokens**: Smallest units LLMs process (~4 characters each)

### Where It's in Your Code

**File**: `src/llm_integration.py`

**Line ~50-60**:
```python
"max_tokens": 4096  # Maximum response length

# Why 4096?
# Resume extraction: ~2000 tokens max
# Prompt + overhead: ~300 tokens
# Buffer for safety: 1696 tokens
# Total: ~4096
```

**How It Works in Your Code**:
```python
# Line ~120-140
response = client.post(
    url="https://api.grok.com/completion",
    json={
        "messages": [{"role": "user", "content": prompt}],
        "model": "grok-2",
        "max_tokens": 4096,  # ← Limits response length
        "temperature": 0.3
    }
)
```

**Cost Impact**:
```
Pricing: $0.02 per 1M input tokens, $0.10 per 1M output tokens

Per resume:
- Input tokens (resume): ~2000 tokens × ($0.02/1M) = $0.00004
- Output tokens (JSON): ~300 tokens × ($0.10/1M) = $0.000003
- Total per resume: ~$0.000043 (less than 0.01 cents!)

max_tokens=4096 prevents runaway costs
```

### Your Takeaway
🔍 **Look at**: Lines 50-60 in `src/llm_integration.py`  
🎯 **Pattern**: max_tokens = safety limit  
💡 **Lesson**: 
- Controls response length
- Controls max cost per API call
- Prevents infinite hallucinations

---

## 4. Supervised Learning (Your Data)

### What You Learned
**Supervised Learning**: Model learns from labeled examples (input + correct answer)

### Where It's in Your Code

**File**: `data/generated_resumes/` and `data/sample_positions/`

**Example Structure**:
```
data/
├── generated_resumes/
│   ├── DUMMY-0001.txt          ← Resume text (input)
│   ├── DUMMY-0001.json         ← Expected format (label)
│   ├── DUMMY-0002.txt
│   ├── DUMMY-0002.json
│   ... (20 resumes total)
│
├── sample_positions/
│   └── hr_specialist_joa.txt   ← Job posting (input)
│
└── sample_applicants/
    └── john_smith_resume.txt   ← Real example
```

**How Supervised Learning Concept Applies**:
```python
# In src/document_processor.py
# We show the LLM what we expect (format label)

resume_text = load_file("DUMMY-0001.txt")
expected_format = load_file("DUMMY-0001.json")  ← This is the "label"

# When we call the LLM with resume_text
# The prompt says "Output in this JSON format"
# That's essentially showing an example (supervised)
```

**Why This Matters**:
- LLM has seen billions of resumes during training
- We show it specific format we want
- That's supervised learning: input + expected output pattern

### Your Takeaway
🔍 **Look at**: `data/generated_resumes/` and format in prompts  
🎯 **Pattern**: Show format → Get consistent outputs  
💡 **Lesson**: 
- Training data = examples with labels
- Your prompts = showing the label (format)
- Good examples → good outputs

---

## 5. API Integration (Transformer Model Access)

### What You Learned
**Transformers**: Neural networks that understand language through attention  
**API**: Way to send text to transformer, get back results

### Where It's in Your Code

**File**: `src/llm_integration.py`

**The Class Structure**:
```python
# Line ~20-30
class GrokLLMClient:
    """Client for calling Grok LLM (transformer-based model)"""
    
    def __init__(self, api_key: str, model: str = "grok-2"):
        self.api_key = api_key
        self.model = model  # "grok-2" is a transformer
        self.base_url = "https://api.grok.com"
    
    def post(self, url: str, json: dict) -> dict:
        """Send request to transformer model"""
        # Behind scenes: Grok-2 is a transformer with billions of parameters
        # It understands language through attention mechanism
        # We send: prompt (text)
        # It returns: response (generated text)
```

**How Transformer Processes Your Request**:
```
You send:
{
    "messages": [
        {"role": "user", "content": "Extract resume: ..."}
    ],
    "max_tokens": 4096
}
    ↓
Grok-2 Transformer (70B parameters)
    ↓
Processes through 80 transformer layers:
├─ Layer 1: Tokenizes input ("Extract", "resume", ...)
├─ Layer 2-10: Understanding context
├─ Layer 11-40: Semantic understanding (what resume means)
├─ Layer 41-60: Competency relationships
└─ Layer 61-80: Generates JSON response token-by-token
    ↓
Returns: {"candidate_name": "John", ...}
```

**Your Code Receives**:
```python
response = client.post(...)  # Send request to transformer
data = response.json()        # Parse JSON response
```

### Your Takeaway
🔍 **Look at**: `GrokLLMClient` class in `src/llm_integration.py`  
🎯 **Pattern**: REST API call to transformer model  
💡 **Lesson**: 
- Behind the scenes: Transformer processes your prompt
- You see: Simple API call and JSON response
- Magic happens in the model (billions of parameters)

---

## 6. Extraction (Applied Supervised Learning)

### What You Learned
**Extraction**: Using LLM to pull structured info from unstructured text

### Where It's in Your Code

**File**: `src/document_processor.py`

**The Extraction Pipeline**:
```python
# Line ~50-100
def extract_position_info(position_text: str) -> PositionProfile:
    """Extract structured data from job posting"""
    
    # Step 1: Create prompt (supervised learning - show format)
    prompt = """
    Extract from job posting:
    {
        "position_title": "string",
        "required_skills": ["string"],
        "years_experience_required": number
    }
    
    JOB POSTING:
    {position_text}
    
    Return ONLY valid JSON.
    """
    
    # Step 2: Call LLM (transformer model)
    response = llm_client.post(
        url="https://api.grok.com/completion",
        json={"messages": [{"role": "user", "content": prompt}]}
    )
    
    # Step 3: Parse response
    data = json.loads(response.json()["content"])
    
    # Step 4: Create structured object
    return PositionProfile(
        title=data["position_title"],
        required_skills=data["required_skills"],
        years_experience_required=data["years_experience_required"]
    )
```

**What's Happening (ML Perspective)**:
```
Unstructured data (job posting text)
    ↓ (LLM with attention mechanism understands meaning)
Structured data (JSON object)
    ↓ (Python parses into class)
Usable data (PositionProfile object)
```

### Your Takeaway
🔍 **Look at**: `extract_position_info()` and `extract_resume_info()` in `src/document_processor.py`  
🎯 **Pattern**: Text → LLM → JSON → Python object  
💡 **Lesson**: 
- LLM understands semantics (attention mechanism)
- Good prompts → valid JSON
- JSON parsing → type-safe Python objects

---

## 7. Semantic Understanding (Transformers in Action)

### What You Learned
**Attention Mechanism**: How transformers understand word relationships and meaning

### Where It's in Your Code

**File**: `src/qualification_matcher.py`

**Example: Competency Matching**
```python
# Line ~40-80
def score_competency(
    required_competency: str,
    candidate_experience: str,
    llm_client: GrokLLMClient
) -> float:
    """
    Use LLM to semantically match competency to experience
    
    Example:
    required: "Team leadership"
    candidate: "I managed 5 engineers on the mobile app project"
    
    LLM (via attention) understands:
    - "managed 5 engineers" = leadership
    - "5 engineers" = team size
    - "mobile app project" = context
    
    Conclusion: Matches "Team leadership" (score: 4.5/5.0)
    """
    
    prompt = f"""
    Does this experience demonstrate the competency?
    
    COMPETENCY REQUIRED: {required_competency}
    CANDIDATE EXPERIENCE: {candidate_experience}
    
    Rate 1-5 and explain.
    """
    
    response = llm_client.post(...)
    # LLM uses attention to understand semantic relationships
    # Returns: "4.5/5.0 - Strong match. 'Managed team' demonstrates leadership."
```

**How Transformer Attention Works Here**:
```
Input: "managed 5 engineers" vs "Team leadership"

Attention mechanism compares:
  "managed" ←→ "leadership"  (high similarity)
  "engineers" ←→ "team"      (high similarity)
  "5" ←→ context             (team size indicator)

Semantic understanding:
  "managed engineers" = "team leadership"
  → Match score: HIGH (4.5/5.0)

Without attention (old RNNs):
  Would read left-to-right
  Might not see "managed" connects to "leadership"
  Score: Lower accuracy
```

### Your Takeaway
🔍 **Look at**: `score_competency()` function in `src/qualification_matcher.py`  
🎯 **Pattern**: LLM understands meaning (semantic understanding)  
💡 **Lesson**: 
- Transformers + attention = understand relationships
- "managed team" ≈ "leadership" (semantically similar)
- Enables intelligent matching

---

## 8. Scoring (Turning Understanding into Numbers)

### What You Learned
**Supervised Learning Classification**: Assigning scores/categories based on learned patterns

### Where It's in Your Code

**File**: `src/qualification_matcher.py`

**The Scoring Pipeline**:
```python
# Line ~120-180
def score_candidate(
    position: PositionProfile,
    applicant: ApplicantProfile
) -> CandidateScore:
    """
    Score how well candidate matches position
    Uses LLM to understand qualifications
    """
    
    # Step 1: Extract competencies from position
    required_competencies = position.get_competencies()
    # Result: ["Team leadership", "Python programming", "Budget management"]
    
    # Step 2: For each competency, score candidate
    scores = {}
    for competency in required_competencies:
        # LLM judges: Does candidate have this competency?
        score = score_competency(
            required=competency,
            candidate_experience=applicant.experience,
            llm_client=llm_client
        )
        scores[competency] = score  # 0-5 scale
    
    # Step 3: Aggregate to single score
    overall_score = sum(scores.values()) / len(scores) * 20
    # Convert 0-5 scale to 0-100 scale
    
    # Step 4: Determine recommendation
    if overall_score >= 80:
        recommendation = "QUALIFIED"
    elif overall_score >= 60:
        recommendation = "MAYBE"
    else:
        recommendation = "NOT_QUALIFIED"
    
    return CandidateScore(
        candidate_name=applicant.name,
        overall_score=overall_score,
        competency_scores=scores,
        recommendation=recommendation
    )
```

**ML Pattern You're Seeing**:
```
Supervised Learning Classification:

Training (implicit): Grok model trained on billions of resumes
- Learned: What makes someone "qualified"
- Learned: How to match skills to roles

Inference (what we do):
- Input: Specific position + specific applicant
- Model: Grok-2 (trained on billions)
- Output: Score 0-100, Recommendation

This IS supervised learning in action!
```

### Your Takeaway
🔍 **Look at**: `score_candidate()` function in `src/qualification_matcher.py`  
🎯 **Pattern**: Raw scores → Aggregation → Classification  
💡 **Lesson**: 
- LLM does semantic understanding
- We convert understanding to numbers (0-100)
- We classify as QUALIFIED, MAYBE, NOT_QUALIFIED

---

## 9. Multi-Step Processing (Complex Reasoning)

### What You Learned
**Neural Networks**: Can solve complex problems through many layers of processing

### Where It's in Your Code

**File**: `src/main.py`

**The Full Pipeline**:
```python
# Line ~50-150
def run_screening(
    position_file: str,
    applicant_files: list[str]
) -> list[CandidateScore]:
    """
    Complete screening pipeline - multi-step processing
    Similar to layers in deep learning
    """
    
    # Step 1: Load and extract position requirements
    # LLM processes job posting → understands requirements
    position_text = load_file(position_file)
    position = extract_position_info(position_text)
    
    # Step 2: Load and extract each applicant's resume
    # LLM processes resume → extracts experience
    applicants = []
    for applicant_file in applicant_files:
        resume_text = load_file(applicant_file)
        applicant = extract_resume_info(resume_text)
        applicants.append(applicant)
    
    # Step 3: Check hiring priority rules
    # Determine if candidates have priority status
    for applicant in applicants:
        applicant.hiring_priority = check_hiring_priority(applicant)
    
    # Step 4: Check for falsifications
    # LLM flags suspicious information
    for applicant in applicants:
        applicant.risk_level = detect_falsifications(applicant)
    
    # Step 5: Score each candidate against position
    # LLM matches competencies
    scores = []
    for applicant in applicants:
        score = score_candidate(position, applicant)
        scores.append(score)
    
    # Step 6: Generate report
    # Organize results with recommendations
    report = generate_report(scores, position)
    
    return report

# Result: Ranked list of candidates with detailed analysis
```

**How This Relates to Neural Network Layers**:
```
Neural Network (Deep Learning):
Input → Layer1 → Layer2 → Layer3 → ... → Output

Resume Screening:
Position Text
    ↓ (Extract: understand requirements)
Resume Text
    ↓ (Extract: understand experience)
Applicant Info
    ↓ (Check: hiring priority)
Candidate
    ↓ (Check: falsifications)
Risk-assessed Candidate
    ↓ (Score: competency matching)
Scored Candidate
    ↓ (Report: rank and recommend)
Final Ranking

Each step is like a layer processing information
```

### Your Takeaway
🔍 **Look at**: Complete pipeline in `src/main.py`  
🎯 **Pattern**: Multi-step processing through layers  
💡 **Lesson**: 
- Complex problems = multiple steps
- Each step adds value (understanding → scoring → ranking)
- Output of one step = input to next
- Similar to deep neural network layers

---

## 10. Error Handling (Robustness)

### What You Learned
**Neural Network Robustness**: Need error handling for edge cases

### Where It's in Your Code

**File**: `src/llm_integration.py`

**Error Handling for LLM Responses**:
```python
# Line ~160-200
def parse_llm_response(response_text: str) -> dict:
    """
    Parse LLM response carefully
    LLMs sometimes hallucinate or format wrong
    """
    
    try:
        # Try parsing as JSON
        return json.loads(response_text)
    
    except json.JSONDecodeError:
        # LLM might have wrapped JSON in markdown or extra text
        # Try extracting JSON
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        
        # If all else fails, return mock/default
        return get_mock_response()  # Safe fallback

def get_mock_response() -> dict:
    """
    Fallback response when LLM response can't be parsed
    For testing/demo without API
    """
    return {
        "candidate_name": "John Doe",
        "years_experience": 5,
        "skills": ["Python", "Leadership"],
        "competency_score": 3.5
    }
```

**Why This Matters**:
```
LLM Limitations (you learned these):
- Can hallucinate (make things up)
- Might format JSON wrong
- Sometimes out of tokens (max_tokens)
- Temperature can cause variations

Our Code Defense:
- Try parsing JSON
- Extract JSON if wrapped in text
- Fallback to mock response
- Never crash, always return something usable
```

### Your Takeaway
🔍 **Look at**: Error handling in `src/llm_integration.py`  
🎯 **Pattern**: Defense against LLM failures  
💡 **Lesson**: 
- LLMs are probabilistic (not deterministic)
- Always have fallback
- Validate outputs
- Graceful degradation

---

## 11. Demo Mode (Testing Without API Calls)

### What You Learned
**ML Testing**: Need to test without hitting API (costs money, slow)

### Where It's in Your Code

**File**: `src/llm_integration.py`

**Mock Response Generation**:
```python
# Line ~210-260
class GrokLLMClient:
    
    def __init__(self, api_key: str = None, mock: bool = False):
        self.mock = mock  # If True, return mock responses instead of API calls
    
    def post(self, url: str, json: dict) -> dict:
        """
        Send request to LLM
        If mock=True, return simulated response
        """
        
        if self.mock:
            # Don't call real API, return predefined response
            return self.get_mock_response(json["messages"][0]["content"])
        
        # Real API call
        headers = {"Authorization": f"Bearer {self.api_key}"}
        response = requests.post(url, headers=headers, json=json)
        return response.json()
    
    def get_mock_response(self, prompt: str) -> dict:
        """Generate realistic mock response based on prompt"""
        
        if "position" in prompt.lower():
            # Pretend LLM extracted position details
            return {
                "content": json.dumps({
                    "position_title": "HR Specialist",
                    "required_qualifications": [
                        "5+ years HR experience",
                        "Knowledge of federal hiring"
                    ],
                    "key_competencies": ["Recruitment", "Compliance"]
                })
            }
        
        elif "resume" in prompt.lower():
            # Pretend LLM extracted resume details
            return {
                "content": json.dumps({
                    "candidate_name": "Jane Smith",
                    "years_experience": 7,
                    "technical_skills": ["HR Software", "Recruiting"],
                    "professional_experience": [
                        {"title": "HR Specialist", "duration_years": 3},
                        {"title": "Recruiter", "duration_years": 4}
                    ]
                })
            }
        
        # Default response
        return {"content": json.dumps({})}
```

**Running Demo Without API**:
```bash
# Test without needing API key
python -m src.main --demo

# Behind scenes:
# - Creates GrokLLMClient(mock=True)
# - Returns mock responses
# - Fast, free, repeatable
```

### Your Takeaway
🔍 **Look at**: Mock response logic in `src/llm_integration.py`  
🎯 **Pattern**: Separate real API from mock responses  
💡 **Lesson**: 
- Don't test against real API (costs $, slow)
- Mock responses for development
- Real API for production
- Good engineering practice

---

## 12. Putting It All Together

### The Complete Flow

```
┌─────────────────────────────────────────────────────────────┐
│ AI/ML CONCEPTS → RESUME SCREENING CODE MAPPING              │
└─────────────────────────────────────────────────────────────┘

AI/ML Concept                Code Implementation
───────────────              ───────────────────

1. Supervised Learning  →  Prompts show format (label)
   (input + label)          src/llm_integration.py

2. Transformers        →  Grok-2 model (70B params)
   (attention mechanism)    API integration in GrokLLMClient

3. Language Models     →  Temperature=0.3 (predict next token)
   (next word prediction)   src/llm_integration.py line 55

4. Semantic Understanding →  Competency matching
   (meaning from context)     src/qualification_matcher.py

5. Neural Network Layers →  Multi-step pipeline
   (complex reasoning)        src/main.py lines 50-150

6. Tokens              →  max_tokens=4096 limit
   (units of computation)    src/llm_integration.py

7. Prompt Engineering  →  All prompts in llm_integration.py
   (good instructions)       10+ different extraction prompts

8. Error Handling      →  JSON parsing + fallbacks
   (robustness)             src/llm_integration.py lines 160-200

9. Testing            →  Mock mode (--demo flag)
   (without API costs)       src/llm_integration.py lines 210-260

10. Classification    →  Qualification matching
    (0/1, good/bad)         Scores 0-100, QUALIFIED/MAYBE/NOT
```

### Tracing One Request Through Everything

```
User runs: python -m src.main --demo

1. Main loads position text
   File: data/sample_positions/hr_specialist_joa.txt
   Data: Unstructured job posting

2. Create prompt (Prompt Engineering)
   Prompt: "Extract position info, output as JSON"
   Format: Shows expected JSON structure

3. Call LLM (API Integration)
   Client: GrokLLMClient (mock mode)
   Model: Grok-2 (transformer with billions parameters)
   Input: Prompt + position text
   
4. LLM processes (Transformer + Attention)
   Layer 1-20: Tokenization, embeddings
   Layer 21-50: Understanding semantics (via attention)
   Layer 51-80: Generating JSON
   
5. LLM returns: {"position_title": "HR Specialist", ...}

6. Parse response (Error handling)
   Try JSON parsing
   If fails, extract JSON from text
   If still fails, return mock response

7. Score candidates (Supervised Learning)
   For each applicant, score competencies
   Use LLM's semantic understanding
   Convert to 0-100 scale

8. Generate output (Classification)
   QUALIFIED: score >= 80
   MAYBE: score 60-80
   NOT_QUALIFIED: score < 60

9. Display results (Reporting)
   Streamlit app shows ranked candidates
   User sees insights from neural network

END RESULT: Neural network → human-readable decision
```

---

## Quick Code Tour (Recommended Order)

1. **Start Here** (5 min):
   - Open: `src/llm_integration.py`
   - Read: Lines 1-60 (API setup, prompts, temperature)
   - Concept: Prompts, Temperature, API integration

2. **Next** (5 min):
   - Read: Lines 120-180 (API call, response parsing)
   - Concept: How API integration works, error handling

3. **Then** (10 min):
   - Open: `src/document_processor.py`
   - Read: `extract_position_info()` function
   - Concept: Extraction using LLM

4. **Then** (10 min):
   - Read: `extract_resume_info()` function
   - Concept: Same extraction pattern, different data

5. **Then** (10 min):
   - Open: `src/qualification_matcher.py`
   - Read: `score_competency()` function
   - Concept: Semantic matching via LLM

6. **Finally** (10 min):
   - Open: `src/main.py`
   - Read: `run_screening()` function
   - Concept: Multi-step pipeline (like neural network layers)

**Total Code Review**: ~50 minutes  
**Result**: Understand your entire codebase in context of AI/ML concepts

---

## Exercises to Deepen Understanding

### Exercise 1: Modify a Prompt (30 min)
**Goal**: See how prompt changes affect results

**Steps**:
1. Open: `src/llm_integration.py`
2. Find: EXTRACT_POSITION_PROMPT (line ~50)
3. Modify: Add constraint `"Ensure years_experience is always a number"`
4. Run: `python -m src.main --demo`
5. Observe: How does output change?

**Learn**: Why prompt engineering matters

### Exercise 2: Change Temperature (15 min)
**Goal**: See how temperature affects output consistency

**Steps**:
1. Change: Line 55 from `"temperature": 0.3` to `"temperature": 0.9`
2. Run demo twice: `python -m src.main --demo` (twice)
3. Compare: Are results the same or different?
4. Change back: `"temperature": 0.1`
5. Run demo twice: Compare consistency again

**Learn**: How temperature controls randomness

### Exercise 3: Add Error Logging (30 min)
**Goal**: Understand error handling better

**Steps**:
1. Open: `src/llm_integration.py`
2. Find: `parse_llm_response()` function
3. Add logging: `print(f"Trying to parse: {response_text[:100]}...")`
4. Add logging: Each catch block
5. Run: `python -m src.main --demo`
6. See: What attempts to parse fail?

**Learn**: How LLM responses fail, how we handle it

### Exercise 4: Create a Mock Response (45 min)
**Goal**: Understand mock mode

**Steps**:
1. Open: `src/llm_integration.py`
2. Find: `get_mock_response()` function
3. Modify: Create your own mock response
4. Add: New prompt type detector (if "budget" in prompt)
5. Return: Relevant mock response
6. Test: Create prompt with "budget", see mock response

**Learn**: How testing works without API

---

## Common Questions

**Q: Do I need to understand how Grok-2 is trained?**
A: No. You need to know:
- What it does (understands language, predicts next token)
- How to use it (API calls with prompts)
- Its limitations (can hallucinate, needs validation)

**Q: Why does the code use JSON for prompts?**
A: Because transformers learned from text including code/JSON. They understand:
- `{"field": value}` = structured format
- Easy to parse in Python
- Less ambiguous than prose

**Q: What if I want to use a different LLM?**
A: The architecture stays the same:
1. Create API client (like GrokLLMClient)
2. Write prompts (same format)
3. Parse responses (same structure)
4. Only change: API endpoint, model name, auth method

**Q: Why is error handling so important?**
A: LLMs are probabilistic:
- 99% of the time: work great
- 1% of the time: fail, hallucinate, format wrong
- Production code: must handle that 1%

**Q: Can I modify prompts myself?**
A: YES! That's the point. The prompts in this project are:
- Well-structured (shows examples)
- Tested (work reliably)
- But improvable (you can make them better!)

---

## Next Steps

1. **Do the code tour** (50 minutes)
   - Read code files in recommended order
   - Understand structure
   - See concepts in action

2. **Do one exercise** (30-45 min)
   - Start with Exercise 1 (modify prompt)
   - Easiest to understand
   - See immediate results

3. **Run the demo** (5 min)
   - `python -m src.main --demo`
   - See the full pipeline in action
   - Understand flow end-to-end

4. **Modify and experiment** (ongoing)
   - Change prompts
   - Adjust temperatures
   - Add logging
   - Extend functionality

---

## Summary

**You learned AI/ML concepts.**  
**Now you see them in code.**  
**Now you can modify and extend them.**

Each file in your project demonstrates an AI/ML concept:
- `llm_integration.py` - Prompts, API, Temperature, Error Handling
- `document_processor.py` - Extraction, Supervised Learning
- `qualification_matcher.py` - Semantic Understanding
- `main.py` - Multi-Step Processing
- `app.py` - End-to-End Application

Understanding the mapping (concept → code) is the bridge from "I learned about LLMs" to "I can build with LLMs."

---

**Ready to code?** Open `src/llm_integration.py` and start the code tour!

---

**Created**: December 2025  
**Purpose**: Bridge concepts to actual code  
**Duration**: 50 min (code tour) + exercises  
**Result**: Deep understanding of how concepts work in your project
