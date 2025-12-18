# AI → ML → LLM Learning Progression

**Purpose**: Map your learning path from AI/ML fundamentals → LLM mastery → Resume Screening project

---

## Your Complete Learning Journey

```
START HERE
    ↓
┌──────────────────────────────────────────┐
│ Phase 1: AI/ML Foundations               │
│ (4 hours)                                │
│ Read: AI_ML_FUNDAMENTALS.md              │
│ - What is ML                             │
│ - Neural Networks                        │
│ - Deep Learning                          │
│ - Transformers                           │
│ - Language Models                        │
│ - LLMs basics                            │
└──────────────────────────────────────────┘
    ↓ (foundations solid?)
┌──────────────────────────────────────────┐
│ Phase 2: LLM Deep Dive                   │
│ (Choose your path - see below)           │
│ - Quick Path: 1 hour                     │
│ - Proper Path: 12 days                   │
│ - Code-focused: 6 hours                  │
└──────────────────────────────────────────┘
    ↓ (understand LLMs?)
┌──────────────────────────────────────────┐
│ Phase 3: Project Implementation          │
│ (Your resume_screening project)          │
│ - Run demo                               │
│ - Modify prompts                         │
│ - Extend functionality                   │
│ - Build understanding                    │
└──────────────────────────────────────────┘
    ↓
YOU ARE AN LLM EXPERT
```

---

## Phase 1: AI/ML Foundations ✅

**File**: `AI_ML_FUNDAMENTALS.md` (4 hours)

**What You'll Learn**:
- Supervised vs Unsupervised Learning
- How neural networks learn
- Why deep learning matters
- Transformer architecture & attention
- Language models (next word prediction)
- Large language models (scaling)
- GenAI concepts
- Tokens and cost
- Prompt engineering basics

**After Phase 1, You'll Know**:
- ✅ What machine learning is
- ✅ Why neural networks work
- ✅ How transformers understand language
- ✅ Why bigger models are better
- ✅ What "temperature" means
- ✅ How to write basic prompts

**Self-Check**: Can you explain what attention mechanism does?

---

## Phase 2: LLM Deep Dive (Choose Your Path)

### Path A: Quick Understanding (1-2 hours)
**For**: You want the essentials without deep dive  
**Files**:
1. `LLM_CHEAT_SHEET.md` (2 pages, 20 min)
   - Quick reference
   - Key concepts
   - Code patterns
   - Common gotchas

2. `LLM_PACKAGE_SUMMARY.md` (30 min)
   - Project overview
   - Module descriptions
   - Quick start examples

3. `LLM_PACKAGE_VISUAL_OVERVIEW.md` (10 min)
   - Diagrams
   - Visual flow

**Result**: Understand LLMs enough to use them in the project

---

### Path B: Proper Understanding (12 days, 2-3 hours/day)
**For**: You want comprehensive mastery  
**Sequence**:

**Days 1-2: Foundations (Refresher)**
- Read: `LLM_LEARNING_ROADMAP.md` - Level 0
- Do: Exercises on embeddings

**Days 3-5: Core Concepts**
- Read: `LLM_LEARNING_ROADMAP.md` - Level 1-2
- Concepts: Transformers, Attention, Tokenization
- Code: Review `src/llm_integration.py` lines 1-50

**Days 6-8: Advanced Topics**
- Read: `LLM_LEARNING_ROADMAP.md` - Level 3-4
- Concepts: Fine-tuning, Prompting, API integration
- Code: Review full `src/llm_integration.py`

**Days 9-11: Application**
- Read: `LLM_CONCEPTS_GUIDE.md` - Sections 14-15
- Project: Understand the full pipeline
- Code: Review `src/main.py` and integration

**Day 12: Capstone**
- Read: `LLM_LEARNING_ROADMAP.md` - Capstone
- Do: Modify a prompt and test
- Reflect: What surprised you?

**Files Used**:
- `LLM_LEARNING_ROADMAP.md` (primary guide)
- `LLM_CONCEPTS_GUIDE.md` (reference for details)
- `LLM_LEARNING_RESOURCES_INDEX.md` (navigate topics)

**Result**: Expert-level understanding of LLMs and resume screening

---

### Path C: Code-Focused (6 hours, 2-3 sessions)
**For**: You learn best by reading/modifying code  
**Sequence**:

**Session 1: API Integration (2 hours)**
- Read: `AI_ML_FUNDAMENTALS.md` sections 1-8 (quick)
- Code: Study `src/llm_integration.py`
  - GrokLLMClient class (understand structure)
  - API calls (how requests/responses work)
  - Error handling (why it's important)
  - Mock responses (testing without API)
- Do: Modify a prompt in `src/llm_integration.py` line X

**Session 2: Extraction Pipeline (2 hours)**
- Read: `LLM_CONCEPTS_GUIDE.md` sections 1-3
- Code: Study `src/document_processor.py`
  - How documents are loaded
  - How prompts are created
  - How responses are parsed
- Do: Add error handling to JSON parsing

**Session 3: Application & Integration (2 hours)**
- Read: `LLM_CONCEPTS_GUIDE.md` sections 12-15
- Code: Study `src/main.py` and `app.py`
  - Full pipeline from document to scoring
  - How results are displayed
  - How to extend functionality
- Do: Add a new metric or output format

**Result**: Ability to modify and extend the project

---

## Phase 3: Project Implementation

After finishing Phase 2, you're ready to work with the resume_screening project.

### Run the Demo
```bash
# See LLMs in action
python -m src.main --demo

# What happens?
# 1. Loads sample position & applicants
# 2. Uses LLM to extract competencies
# 3. Scores candidates
# 4. Outputs results
```

### Understand Each Component

| Component | Purpose | When to Study |
|-----------|---------|---------------|
| `llm_integration.py` | API client, prompts, parsing | Phase 2 Session 1 |
| `document_processor.py` | Extract text, call LLM | Phase 2 Session 2 |
| `qualification_matcher.py` | Score candidates 0-100 | After Session 2 |
| `hiring_priority.py` | Determine hiring eligibility | After scoring understood |
| `falsification_detector.py` | Detect application issues | For risk assessment |
| `cms_scoring_rules.py` | CMS-specific rules | For government hiring |
| `reporting.py` | Export results (CSV, JSON) | For output formats |
| `main.py` | CLI orchestration | For end-to-end flow |
| `app.py` | Streamlit web UI | For user interface |

### Practice Modifications

1. **Easy** (30 min): Change a prompt
   - Edit `src/llm_integration.py`
   - Modify extraction prompt
   - Run demo, see results change

2. **Medium** (1 hour): Add a new metric
   - Add to `qualification_matcher.py`
   - Score something new
   - Update reporting

3. **Hard** (2+ hours): Create a new pipeline
   - New document type
   - New scoring rule
   - Integrate with main.py

---

## Decision Tree: Which Path?

```
Do you want to understand LLMs quickly?
├─ YES, just the essentials
│  └─ → Path A (Quick) - 1-2 hours
│
├─ NO, I want deep understanding
│  └─ YES, I like theory + practice
│     └─ → Path B (Proper) - 12 days
│
└─ NO, I want to learn by coding
   └─ → Path C (Code-Focused) - 6 hours
```

### My Recommendation

**If you're starting fresh**: Path B (Proper, 12 days)
- Most comprehensive
- Build strong foundations
- Ready for any future AI work

**If you're in a hurry**: Path A (Quick, 1-2 hours)
- Get up and running
- Understand basics
- Can deep dive later if needed

**If you're an experienced engineer**: Path C (Code, 6 hours)
- Learn through code
- Understand the actual implementation
- Jump to modifications quickly

---

## File Dependency Map

```
AI_ML_FUNDAMENTALS.md
    ↓ (read first - 4 hours)
    ├─→ LLM_CHEAT_SHEET.md (if Path A)
    ├─→ LLM_LEARNING_ROADMAP.md (if Path B)
    └─→ src/llm_integration.py (if Path C)
    
All paths lead to:
    LLM_CONCEPTS_GUIDE.md (reference)
    ↓
Project code:
    src/llm_integration.py
    src/document_processor.py
    src/main.py
    app.py
```

---

## Time Investment Summary

| Path | Total Time | Depth | Best For |
|------|-----------|-------|----------|
| **Foundations** (Phase 1) | 4 hours | Core concepts | Everyone |
| **Path A** (Quick) | 1-2 hours | Essentials | Busy people |
| **Path B** (Proper) | 12 days (24-36 hrs) | Expert | Serious learners |
| **Path C** (Code) | 6 hours | Practical | Developers |
| **All phases** | 40-48 hours | Master | Deep mastery |

---

## Progress Tracking

### Phase 1: Foundations
- [ ] Understand ML basics (supervised learning)
- [ ] Understand neural networks
- [ ] Understand transformers
- [ ] Understand language models
- [ ] Take self-assessment quiz in AI_ML_FUNDAMENTALS.md
- [ ] Can explain why LLMs are just big language models?

### Phase 2: LLM Deep Dive
**If Path A**:
- [ ] Read LLM_CHEAT_SHEET.md
- [ ] Read LLM_PACKAGE_SUMMARY.md
- [ ] Understand key API concepts

**If Path B**:
- [ ] Complete Levels 0-4 (Days 1-11)
- [ ] Complete Capstone (Day 12)
- [ ] Can explain transformer architecture?
- [ ] Can write a prompt?
- [ ] Can explain fine-tuning?

**If Path C**:
- [ ] Understand llm_integration.py
- [ ] Understand document_processor.py
- [ ] Can modify a prompt?
- [ ] Can run the demo?

### Phase 3: Project Implementation
- [ ] Run: `python -m src.main --demo`
- [ ] Understand each module's purpose
- [ ] Modify one prompt and test
- [ ] Extend one component

---

## FAQ: Which Path Should I Take?

**Q: I have 2 weeks and want real expertise**  
A: Take Path B (Proper). It's designed as a 12-day learning journey with exercises.

**Q: I have 4 hours and need to get working**  
A: Take Path A (Quick). You'll understand enough to use and modify the system.

**Q: I learn better from code than theory**  
A: Take Path C (Code-Focused). Study the actual implementation while learning concepts.

**Q: I want to know EVERYTHING about LLMs**  
A: Do Path B then use `LLM_CONCEPTS_GUIDE.md` as reference for deep dives.

**Q: Do I really need to understand transformers?**  
A: Yes. Transformers are the core of LLMs. It's 45 minutes in AI_ML_FUNDAMENTALS.md section 4.

**Q: What if I get stuck?**  
A: Use `LLM_LEARNING_RESOURCES_INDEX.md` to find explanations and resources.

---

## Integration with Resume Screening Project

### How Learning → Doing Works

```
1. Learn AI/ML Fundamentals (Phase 1)
   └─ Why neural networks matter
     └─ Understand `src/llm_integration.py` architecture

2. Learn LLMs (Phase 2)
   └─ How to write good prompts
     └─ Improve extraction quality in project

3. Project Implementation (Phase 3)
   └─ Apply learning
     └─ Modify prompts, add features, extend system
```

### Exercises in Each Phase

**Phase 1 - AI_ML_FUNDAMENTALS.md**:
- Section 12: Self-assessment quiz (9 questions)
- No code exercises (theory foundation)

**Phase 2 - Your Choice**:
- **Path A**: No exercises (just reading)
- **Path B**: 12+ hands-on exercises in LLM_LEARNING_ROADMAP.md
- **Path C**: Modify code while learning

**Phase 3 - Project Work**:
- Easy: Modify prompts
- Medium: Add metrics
- Hard: Create new pipelines

---

## Recommended Schedule

### Option 1: Intensive (2 weeks)
```
Week 1:
  Day 1-2: AI_ML_FUNDAMENTALS.md (Phases 1)
  Day 3-4: LLM_LEARNING_ROADMAP.md (Levels 0-1)
  Day 5-7: LLM_LEARNING_ROADMAP.md (Levels 2-3)

Week 2:
  Day 8-9: LLM_LEARNING_ROADMAP.md (Level 4 + Capstone)
  Day 10-12: Project implementation (Phase 3)
  Day 13-14: Extensions and mastery
```

### Option 2: Moderate (1 month)
```
Week 1: AI_ML_FUNDAMENTALS.md (4 hours in chunks)
Week 2: LLM_CHEAT_SHEET.md + CONCEPTS_GUIDE.md (reference as needed)
Week 3: Project implementation and code understanding
Week 4: Modifications and extensions
```

### Option 3: Casual (6 weeks)
```
Daily: 30-60 min learning/coding
Week 1: Fundamentals (read a bit, absorb)
Week 2-3: LLM concepts (at your pace)
Week 4-5: Project implementation (apply learning)
Week 6: Extensions and consolidation
```

---

## Success Criteria

### After Phase 1, You Can:
- [ ] Explain what supervised learning is
- [ ] Describe how neural networks learn
- [ ] Explain the attention mechanism
- [ ] Describe how language models predict words
- [ ] Explain why "larger is better" in ML
- [ ] Know why tokens matter
- [ ] Understand temperature in predictions

### After Phase 2, You Can:
- [ ] Write effective prompts for LLMs
- [ ] Explain transformer architecture
- [ ] Understand API integration patterns
- [ ] Know when LLMs will fail
- [ ] Use the Grok API effectively
- [ ] Understand JSON parsing and validation
- [ ] Know prompt engineering best practices

### After Phase 3, You Can:
- [ ] Run the resume screening demo
- [ ] Modify extraction prompts
- [ ] Add new metrics to scoring
- [ ] Extend the system with new features
- [ ] Debug LLM integration issues
- [ ] Optimize for cost/speed
- [ ] Create new document type handlers

---

## Common Mistakes to Avoid

1. **Skipping Phase 1**: Theory foundation matters
   - Many give up on LLMs without understanding fundamentals
   - 4 hours now saves 40 hours of confusion

2. **Choosing wrong path**: Match your learning style
   - Theory-lover → Path B (Proper)
   - Busy person → Path A (Quick)
   - Coder → Path C (Code-Focused)

3. **Not doing exercises**: Theory alone doesn't stick
   - Phase 1: Answer quiz in section 12
   - Phase 2: Do exercises in roadmap
   - Phase 3: Actually modify the code

4. **Trying to memorize math**: You don't need to
   - Understanding concepts > memorizing formulas
   - Implementation details matter, not equations

5. **Not running the demo**: Seeing it work accelerates learning
   - After Phase 2, run: `python -m src.main --demo`
   - See your learning in action

---

## Resources During Learning

### When You Get Stuck

1. **Concept unclear?**
   - Reread relevant section in AI_ML_FUNDAMENTALS.md
   - Watch 3Blue1Brown video (recommended in section 14)

2. **Code confusing?**
   - Read src/llm_integration.py with comments
   - Run the demo and trace execution
   - Modify one line at a time, observe changes

3. **LLM behavior unexpected?**
   - Read LLM_CONCEPTS_GUIDE.md section on limitations
   - Check your prompt structure
   - Try temperature adjustments

4. **Need navigation?**
   - Use LLM_LEARNING_RESOURCES_INDEX.md
   - It has cross-references to all topics

---

## Next Steps (Right Now)

1. **Right now** (5 min): Choose your path
   - Which appeals to you? A, B, or C?
   - Read the section above for your path

2. **Today** (1-2 hours): Start Phase 1
   - Read: AI_ML_FUNDAMENTALS.md
   - Don't read everything at once
   - Take breaks, absorb concepts

3. **This week**: Finish Phase 1
   - Complete AI_ML_FUNDAMENTALS.md
   - Take self-assessment quiz (section 12)
   - Review any confusing sections

4. **Next week**: Start Phase 2
   - Choose Path A, B, or C
   - Follow the structure
   - Don't rush

5. **Week 3**: Phase 3 - Project Implementation
   - Run demo
   - Modify prompts
   - Build confidence

---

**Ready to start?** Begin with `AI_ML_FUNDAMENTALS.md` section 1: "Machine Learning Basics"

---

**Created**: December 2025  
**Purpose**: Guide your learning from fundamentals to LLM expertise  
**Duration**: 4 hours (Phase 1) + 1-36 hours (Phase 2, choose path)  
**Result**: Ability to understand, modify, and extend the resume_screening project
