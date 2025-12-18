# LLM Learning Resources Index

Quick reference for learning LLM concepts in the resume_screening project.

## 📚 Three Main Learning Resources

### 1. **LLM_CONCEPTS_GUIDE.md** (Reference Manual)
**Best for**: Understanding "what" and "why"  
**Topics covered**:
- What is an LLM (stateless, probabilistic, token-based)
- Prompt engineering (good vs bad prompts, techniques)
- REST API integration (authentication, responses, errors)
- JSON parsing (handling responses, fallbacks)
- Document extraction workflow (resume, position, SF-50, DD-214)
- Tokens & context windows (costs, limits)
- Demo vs production mode
- Data structures (ApplicantProfile, PositionProfile, QualificationAssessment)
- Error handling (common failures, solutions)
- How to modify and extend LLM components
- Cost considerations
- 4 hands-on exercises with solutions

**Read this when**: You have a question about a concept (use Ctrl+F to search)

---

### 2. **LLM_LEARNING_ROADMAP.md** (Step-by-Step Path)
**Best for**: Learning through doing (hands-on exercises)  
**Structure**: 6 Levels + Capstone Project

**Level 1 (Days 1-2)**: Foundations
- What LLMs are
- Why prompts matter
- What tokens are

**Level 2 (Days 3-4)**: API Integration
- Authentication
- HTTP responses
- Error handling

**Level 3 (Days 5-6)**: Document Extraction
- Extract position descriptions
- Extract resumes
- Debug extraction issues

**Level 4 (Days 7-8)**: Advanced Prompt Engineering
- Add constraints
- A/B test prompts
- Add few-shot examples

**Level 5 (Days 9-10)**: Extending the System
- Add new LLM methods
- Add validation
- Implement fallbacks

**Level 6 (Days 11-12)**: Production Readiness
- Switch to real Grok API
- Add monitoring & logging
- Add caching

**Capstone**: Customize scoring rules for your organization

**Read this when**: You want to learn systematically (recommended: 2 hours/day for 12 days)

---

### 3. **This File (LLM_LEARNING_RESOURCES_INDEX.md)** (Quick Navigation)
**Best for**: Finding what you need fast

---

## 🎯 Learning by Goal

### Goal: Understand How Prompts Work
1. Read: `LLM_CONCEPTS_GUIDE.md` → Section 2 (Prompts & Prompt Engineering)
2. Practice: `LLM_LEARNING_ROADMAP.md` → Level 1.2 (Understand Prompts)
3. Code: Open `src/llm_integration.py`, find `extract_resume_content()` method

---

### Goal: Get Started Fast (30 minutes)
1. Read: `LLM_CONCEPTS_GUIDE.md` → Sections 1, 2 (skim)
2. Run: `python -m src.main --demo`
3. Check output: `output/` folder for generated reports
4. Explore: Open `src/llm_integration.py` and find the mock response generator

---

### Goal: Understand the Entire Data Flow
1. Read: `LLM_CONCEPTS_GUIDE.md` → Section 5 (Document Extraction Workflow)
2. Trace code:
   - Start: `src/main.py` → `_process_position()`
   - Call: `document_processor.process_position_description()`
   - Inside: `llm_client.extract_position_requirements()`
   - LLM call: `_call_grok(prompt)`
   - Parse result: `_parse_json_response()`
   - Return: `LLMResponse` with `parsed_data`
3. Practice: Add print statements to trace the flow

---

### Goal: Switch to Real Grok API (Production)
1. Read: `LLM_CONCEPTS_GUIDE.md` → Section 3 (API Integration)
2. Get API key: https://console.x.ai
3. Follow: `LLM_LEARNING_ROADMAP.md` → Level 6.1 (Switch to Real Grok API)
4. Test: `python -m src.main --demo` (with DEMO_MODE=False)

---

### Goal: Add a New Extraction Task
1. Read: `LLM_CONCEPTS_GUIDE.md` → Section 10 (Modifying & Extending)
2. Understand: Pattern used by existing methods (e.g., `extract_resume_content()`)
3. Follow: `LLM_LEARNING_ROADMAP.md` → Level 5.1 (Add a New LLM Method)
4. Implement: New method in `GrokLLMClient`
5. Test: With demo mode first, then production

---

### Goal: Debug an LLM Error
1. Read: `LLM_CONCEPTS_GUIDE.md` → Section 9 (Error Handling)
2. Check logs:
   ```bash
   python -m src.main --demo 2>&1 | grep -i "error"
   ```
3. Common issues:
   - **"Invalid JSON"**: See `LLM_CONCEPTS_GUIDE.md` → 13 (Troubleshooting)
   - **"Missing fields"**: Solution 2 (Provide defaults)
   - **"Different results"**: Solution about temperature

---

## 📖 Code References

### Key Files with LLM Code

| File | Purpose | Key Methods |
|------|---------|-------------|
| `src/llm_integration.py` | LLM client & API | `extract_position_requirements()`, `extract_resume_content()`, `_call_grok()`, `_mock_response()` |
| `src/document_processor.py` | Document extraction | `process_position_description()`, `process_resume()`, `process_sf50()`, `process_dd214()` |
| `src/qualification_matcher.py` | Competency scoring | `assess_candidate()`, `_assess_with_llm()` |
| `src/hiring_priority.py` | Priority evaluation | `verify_hiring_priority()` |
| `src/falsification_detector.py` | Risk detection | `detect_falsification_risks()` |
| `src/main.py` | Orchestrator | `screen_position()`, `_process_position()` |
| `config/settings.py` | Configuration | `DEMO_MODE`, `GROK_API_KEY` |

---

## 💡 Key Concepts Quick Reference

| Concept | Explained In | Key Point |
|---------|-------------|-----------|
| **LLM** | Concepts 1.1 | Predicts text token-by-token |
| **Prompt** | Concepts 2.1 | Instructions to LLM; quality matters |
| **Prompt Engineering** | Concepts 2.2 | Techniques to improve LLM outputs |
| **API Key** | Concepts 3.3 | Authenticates requests; keep secret |
| **Token** | Concepts 6.1 | ~4 characters; costs money |
| **JSON Response** | Concepts 4.1 | Structured output from LLM |
| **Demo Mode** | Concepts 7.1 | Mock LLM for testing (free) |
| **Temperature** | Concepts 3.2 | Randomness: 0.3=deterministic, 1.0=creative |
| **Context Window** | Concepts 6.2 | Max tokens per request (~500K chars) |
| **Confidence** | Concepts 4.3 | How sure LLM/parser is (0-1) |

---

## 🧪 Hands-On Exercises

### Quickest Exercise (5 minutes)
**Modify a Prompt** → `LLM_LEARNING_ROADMAP.md` → Level 1.2

### Medium Exercise (30 minutes)
**Extract Your Own Resume** → `LLM_LEARNING_ROADMAP.md` → Level 3.2

### Deep Dive (2 hours)
**Add a New LLM Method** → `LLM_LEARNING_ROADMAP.md` → Level 5.1

### Production Challenge (4 hours)
**Switch to Real API + Add Monitoring** → `LLM_LEARNING_ROADMAP.md` → Level 6

### Capstone (Full Day)
**Customize Scoring Rules** → `LLM_LEARNING_ROADMAP.md` → Capstone Project

---

## ❓ Common Questions & Answers

### Q: Do I need to read both guides?
**A**: Not necessarily. 
- Start with `LLM_LEARNING_ROADMAP.md` if you learn by doing
- Start with `LLM_CONCEPTS_GUIDE.md` if you prefer theory first
- Use `LLM_CONCEPTS_GUIDE.md` as reference while working through roadmap

### Q: How long does it take to master LLMs?
**A**: 
- **Basics** (understand prompts, API calls): 2-3 days
- **Intermediate** (modify prompts, add methods): 1 week
- **Advanced** (production-grade system): 2-3 weeks

### Q: Do I need to understand transformers and neural networks?
**A**: No. For using LLMs, you need to know:
- What they are (blackbox text predictors)
- How to write good prompts
- How to use APIs
- For deeper understanding, read the papers in Resources section

### Q: Can I use a different LLM (ChatGPT, Claude)?
**A**: Yes! See `LLM_CONCEPTS_GUIDE.md` → Section 10.3 (Switching LLM Providers)

### Q: What if I don't have an API key yet?
**A**: Use demo mode (`DEMO_MODE=True` in `config/settings.py`). It works offline and free.

---

## 🚀 Quick Start Command

```bash
# 1. Go to project root
cd resume_screening

# 2. Run demo (uses fake LLM responses, no API needed)
python -m src.main --demo

# 3. Check output
ls -la output/

# 4. Open and read a guide
# Read LLM_CONCEPTS_GUIDE.md first for foundations
# Then follow LLM_LEARNING_ROADMAP.md step-by-step
```

---

## 📊 Learning Path Recommendation

**For Complete Beginners** (Never used LLMs before):
1. Day 1: Read `LLM_CONCEPTS_GUIDE.md` sections 1-2 (30 min)
2. Day 1: Do `LLM_LEARNING_ROADMAP.md` Level 1 (1 hour)
3. Day 2: Do `LLM_LEARNING_ROADMAP.md` Level 2 (1 hour)
4. Days 3-5: Complete levels 3-4 at your pace
5. Days 6-7: Levels 5-6 and Capstone

**For Experienced Programmers** (New to LLMs only):
1. Skim `LLM_CONCEPTS_GUIDE.md` (30 min) - focus on sections 2, 3, 4
2. Do `LLM_LEARNING_ROADMAP.md` Levels 3-5 (1-2 days)
3. Skip Level 6 until you have real API key

**For LLM Users** (Familiar with ChatGPT/Claude, new to this codebase):
1. Skim `LLM_CONCEPTS_GUIDE.md` (15 min) - focus on sections 3, 5
2. Read `src/llm_integration.py` code (20 min)
3. Do `LLM_LEARNING_ROADMAP.md` Levels 5-6 (1 day)

---

## 🔗 Related Project Files

- **Architecture**: `ARCHITECTURE.md` - System design overview
- **Getting Started**: `GETTING_STARTED.md` - Setup and installation
- **Resume Generator**: `tools/generate_dummy_resumes.py` - Create test data
- **CMS Scoring**: `src/cms_scoring_rules.py` - Scoring algorithm
- **Configuration**: `config/settings.py` - All config variables

---

## 📝 Taking Notes

**Pro tip**: While reading guides, keep a text editor open and:
1. Copy code examples you don't understand
2. Add comments explaining what they do
3. Build a personal "LLM reference notebook"

**Example note**:
```
## What is Temperature?

Temperature controls randomness in LLM outputs:
- 0.3 (used in resume_screening) = deterministic, good for extraction
- 1.0 = creative, good for story writing

Found in: src/llm_integration.py, line 242
```

---

## 🎓 After Mastering This Project

Once you're comfortable with LLMs in this project:

1. **Read papers**: "Attention is All You Need", "In-Context Learning"
2. **Explore advanced**: Chain-of-thought, ReAct, function calling
3. **Build your own**: Create a new LLM-based product
4. **Optimize**: Fine-tune models, reduce hallucinations, improve speed
5. **Deploy**: Scale to production with caching, monitoring, cost optimization

---

**Last Updated**: December 2025  
**Project**: CMS AI Resume Screening Pilot v0.2.0  
**Questions?**: Check `LLM_CONCEPTS_GUIDE.md` or `LLM_LEARNING_ROADMAP.md`
