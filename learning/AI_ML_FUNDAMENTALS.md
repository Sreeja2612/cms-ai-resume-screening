# AI/ML/GenAI Fundamentals Prerequisites

**Goal**: Understand core AI/ML/GenAI concepts you need BEFORE learning LLMs in the resume_screening project.

**Assumption**: You know Python basics (functions, classes, loops, data structures).

---

## Why These Prerequisites Matter

```
Your Journey:

Python Basics ✅ (You're here)
    ↓
AI/ML Fundamentals ← YOU ARE HERE
    ↓
Deep Learning Concepts
    ↓
LLMs & Transformers
    ↓
Resume Screening Project (This repo)
```

Without understanding AI/ML concepts first, LLMs will seem like "magic blackboxes." With them, you'll understand WHY certain patterns are used.

---

## 1. Machine Learning Basics (30 minutes)

### 1.1 What is Machine Learning (ML)?

**Definition**: ML is when computers **learn from data** instead of following explicit instructions.

**Traditional Programming**:
```python
def classify_applicant(years_experience, gpa, certifications):
    if years_experience >= 5 and gpa >= 3.5 and certifications >= 2:
        return "QUALIFIED"
    else:
        return "NOT_QUALIFIED"
```
❌ Problem: Hard-coded rules, breaks for edge cases

**Machine Learning Approach**:
```python
# Give the ML model examples of qualified/unqualified applicants
# The model learns the patterns automatically
model.train(data=[
    {"years_exp": 5, "gpa": 3.5, "certs": 2, "label": "QUALIFIED"},
    {"years_exp": 2, "gpa": 3.0, "certs": 1, "label": "NOT_QUALIFIED"},
    # ... 1000 more examples
])

# Now it can classify new applicants it's never seen
result = model.predict({"years_exp": 6, "gpa": 3.7, "certs": 3})
# Output: "QUALIFIED" (learned the pattern)
```

✅ Better: Learns patterns from data, handles edge cases

### 1.2 Key ML Concepts You Need to Know

| Concept | What It Is | Example in Resume Screening |
|---------|-----------|--------------------------|
| **Training Data** | Examples model learns from | 100 resumes labeled "Qualified"/"Not Qualified" |
| **Features** | Inputs to the model | Years experience, GPA, skills |
| **Labels/Target** | What we want to predict | "Qualified" or "Not Qualified" |
| **Training** | Process of learning patterns | Model sees 100 examples, learns what makes someone qualified |
| **Prediction** | Using learned patterns on new data | Model scores a new resume |
| **Accuracy** | How often model is right | "Model is 85% accurate" |
| **Overfitting** | Model memorizes training data instead of learning patterns | Model is 100% accurate on training data, 60% on new data |

### 1.3 Three Types of ML

#### Supervised Learning (Most Common)
**What**: You have labeled examples (input + correct answer)  
**Example**: Resume classification
```python
# Input: resume text
# Label: "Qualified" or "Not Qualified"
# Model learns: What features predict qualifications?
```
**Used in Resume Screening**: YES - This project uses supervised learning concepts

#### Unsupervised Learning
**What**: You have examples but no labels; model finds patterns  
**Example**: Group similar resumes together
```python
# Input: 1000 resumes
# No labels
# Model groups: "These 100 resumes are similar (probably IT roles)"
```
**Used in Resume Screening**: NOT currently

#### Reinforcement Learning
**What**: Model learns by trial and error with rewards/penalties  
**Example**: Train an AI to play chess
**Used in Resume Screening**: NO

---

## 2. Neural Networks (45 minutes)

### 2.1 What is a Neural Network?

**Simple Explanation**: Software that mimics how brains work.

**Brain Analogy**:
- Your brain has billions of neurons
- Each neuron receives signals from others
- Neurons "fire" (activate) based on signal strength
- Brain learns by strengthening/weakening connections
- Over time, patterns emerge (face recognition, language, etc.)

**Artificial Neural Network (ANN)**:
- Software "neurons" (mathematical operations)
- Organized in layers
- Each layer processes information
- Network learns by adjusting connection weights
- Over time, learns patterns from data

### 2.2 Simple Neural Network Example

```
Input Layer → Hidden Layer → Output Layer
    ↓              ↓              ↓
[years_exp]    [neuron 1]   [Qualified]
[gpa]     →    [neuron 2] →     [or]
[certs]        [neuron 3]   [Not Qualified]
               [neuron 4]

How it works:
1. Inputs → Neurons do math (weighted sum + activation)
2. Neurons → More neurons do more math
3. Final neurons → Output (probability of qualification)
```

**Why This Matters for LLMs**:
- LLMs are just HUGE neural networks
- Instead of 4 hidden neurons, they have billions
- Instead of 3 inputs, they have thousands of dimensions
- Concept is the same; scale is different

### 2.3 Key Concepts

| Concept | Meaning | Analogy |
|---------|---------|---------|
| **Neuron** | Single computational unit | Brain cell |
| **Layer** | Group of neurons | Brain region |
| **Weight** | Connection strength | Synapse strength |
| **Activation Function** | Decides if neuron "fires" | Threshold for neuron firing |
| **Forward Pass** | Data flows through network | Information processing |
| **Backpropagation** | Learning algorithm; adjusts weights | Brain learns from mistakes |
| **Epoch** | One complete pass through training data | One day of learning |
| **Batch** | Group of examples trained together | Group studying together |

---

## 3. Deep Learning (30 minutes)

### 3.1 What is Deep Learning?

**Definition**: Machine learning using **deep neural networks** (many layers).

**Shallow Network** (1-2 hidden layers):
```
Input → Hidden → Output
```
Good for simple problems (classify iris flowers)

**Deep Network** (many hidden layers):
```
Input → Hidden → Hidden → Hidden → Hidden → ... → Output
         Layer1   Layer2   Layer3   Layer4
```
Good for complex problems (image recognition, language understanding)

### 3.2 Deep Learning vs Traditional ML

| Aspect | Traditional ML | Deep Learning |
|--------|----------------|---------------|
| **Layers** | 1-2 | 10-100+ |
| **Complexity** | Linear/simple patterns | Complex, hierarchical patterns |
| **Data needed** | Thousands of examples | Millions of examples |
| **Computation** | CPU fast | GPU/TPU required |
| **Feature engineering** | Manual (you choose features) | Automatic (network learns features) |
| **Example** | Decision trees, SVM | Neural networks, LLMs |

### 3.3 Why Deep Learning for Language?

```
Traditional approach:
Resume → Manual feature extraction → ML classifier
  ↓          (extract keywords,
        word counts, patterns)
         ↓
       "QUALIFIED"

Deep Learning approach:
Resume → Neural Network learns features automatically → Output
  ↓      (words → word meanings → sentence → concepts)
       ↓
     "QUALIFIED"
```

Deep learning can learn that "managed team" and "led people" mean similar things (semantic meaning). Traditional ML can't.

---

## 4. Transformers (45 minutes)

### 4.1 Why Transformers Matter for LLMs

**Question**: How do computers understand language like "John gave Mary a book"?
- Who is John?
- What does "gave" mean in context?
- Who received what?

**Old Approach (RNNs)**: Read word-by-word, forget early context
```
Reading: [John] → [gave] → [Mary] → [a] → [book]
          ↓        ↓        ↓       ↓      ↓
Problem: By "book", we forgot who "John" and "Mary" are
```

**Transformer Approach**: Understand all relationships at once
```
                    "John" ←→ "gave" ← → "Mary" ←→ "book"
                      ↓        ↓         ↓         ↓
Relationships: John is subject, Mary is recipient, book is object
```

### 4.2 The Transformer Architecture (High-Level)

**Components**:
1. **Embeddings**: Convert words to numbers
2. **Positional Encoding**: Remember word order
3. **Attention**: Find relationships between words
4. **Feed-Forward**: Process information
5. **Layers**: Stack of above (12-96 layers typically)

**The Key Innovation - Attention**:
```
Problem: "The bank can break under stress"
- Is "bank" a financial institution or river bank?
- Without context: Can't tell

Attention solution:
- "Can" relates to "break" (action)
- If "financial" nearby → financial bank
- If "river" nearby → river bank

Attention learns these relationships automatically
```

### 4.3 Why This Matters for LLMs

LLMs are just transformers trained on HUGE amounts of text.

```
Input: "John is applying for HR Specialist role"
           ↓
    Transformer layers
    (understanding meaning, context, relationships)
           ↓
Output: [understanding of semantics]
```

**Key insight**: Transformers can understand meaning by looking at word relationships.

---

## 5. Language Models (30 minutes)

### 5.1 What is a Language Model?

**Definition**: A model that predicts the **next word** based on previous words.

**Simple Example**:
```
Input: "The sky is..."
Model thinks: What word usually follows "The sky is"?
Output: blue (highest probability)

Input: "John applied for the..."
Output: job (highest probability)

Input: "Extract resume information. Output as..."
Output: JSON (highest probability in training data)
```

### 5.2 How Language Models Work

**Training Process**:
```
1. Give model billions of text examples
2. Model learns: "After X words, Y usually comes next"
3. Model adjusts weights to predict accurately
4. Repeat for epochs (multiple passes)

Result: Model predicts next word with ~90%+ accuracy
```

**Prediction (Inference)**:
```
User: "Extract resume data. Output as"
Model thinks: What comes after this?
Probability: {"json": 0.95, "csv": 0.03, "xml": 0.02}
Output: "json" (highest probability)

User: "Extract resume data. Output as json:\n{"
Model thinks: What comes after "{"?
Probability: {"name": 0.3, "email": 0.2, ...}
Output: "name" (or "email", randomly based on probabilities)

Repeat until done (generating full JSON response)
```

### 5.3 Temperature (Why It Matters in Resume Screening)

**Temperature**: Controls randomness of predictions

**Temperature = 0.0** (Deterministic):
```
Always pick highest probability word
"Extract resume" → Always outputs same JSON structure
Good for: Extraction (we want consistent results)
```

**Temperature = 1.0** (Creative):
```
Pick words weighted by probability
"Extract resume" → Varies output each time
Good for: Story writing, creative tasks
```

**In Resume Screening**:
```python
# From src/llm_integration.py
"temperature": 0.3  # Slightly variable but mostly consistent
# Why? We want reliable extraction, not creativity
```

---

## 6. Large Language Models (LLMs) (30 minutes)

### 6.1 What Makes an LLM "Large"?

| Aspect | Typical ML Model | Large Language Model |
|--------|-----------------|----------------------|
| **Parameters** | Millions (1M-100M) | Billions-Trillions (7B-175B+) |
| **Training Data** | Millions of examples | Terabytes of internet text |
| **Training Time** | Hours-Days | Weeks-Months |
| **Computation** | GPUs | GPU clusters / TPUs |
| **Cost** | Thousands $ | Millions $ |
| **Capability** | Specific task | General purpose (many tasks) |

### 6.2 Scaling Laws in AI

**Key Insight**: Bigger models are generally better

```
Model Size (parameters)
         ↑
  175B  │ GPT-3, Claude 3 (best at everything)
  70B   │ Llama 2, Grok 2
  13B   │ Llama 2 Small
  7B    │ Llama 2 Small
  1B    │ Decent for simple tasks
         └─────────────────→ Capability
```

**Why?**
- More parameters = more patterns can learn
- More data = better patterns
- More training = better convergence

**For Resume Screening**:
- Grok 2 (70B parameters) is "large" enough
- Can understand competencies, extract resumes, match candidates
- Smaller models might struggle with nuance

### 6.3 What LLMs Can Do

**✅ Good At**:
- Understand language semantically (meaning)
- Follow complex instructions
- Extract information from text
- Write coherent text
- Reason through problems (somewhat)

**❌ Bad At**:
- Math (7 + 5 = ?) - works but not reliable
- Up-to-date info (training data cuts off at some date)
- Reading numbers accurately
- Guaranteed correctness (hallucinations)
- Understanding code perfectly

**For Resume Screening** (Using Prompts):
- Extract position requirements ✅
- Extract resume content ✅
- Match competencies ✅
- Generate explanations ✅
- Count exact years of experience ❌ (must validate)

---

## 7. GenAI (Generative AI) (15 minutes)

### 7.1 What is Generative AI?

**Definition**: AI that **generates new content** (text, images, code, etc.)

**Discriminative AI** (Older):
```python
# Classify: "Is this qualified or not qualified?"
input: resume text
model: "Is this input A or B?"
output: "QUALIFIED" (yes/no, A/B classification)
```

**Generative AI** (Modern LLMs):
```python
# Generate: "Create a job description for this role"
input: role requirements
model: "Generate text based on patterns"
output: Full job description (original content)
```

### 7.2 Generative Models are Language Models

```
All LLMs are generative AI
(They generate the next word, token by token)

In resume_screening:
- Model generates JSON (structured text)
- Model generates explanations (prose)
- Model generates recommendations (predictions)

All of it is "generation" at the token level
```

---

## 8. Tokens (What's Special About LLMs?)

### 8.1 Why Tokens?

**Tokens**: Smallest units LLMs process (≈4 characters each)

**Why not just words?**
```
Words: "processing" = 1 word

Tokens: 
  "pro" = token
  "cess" = token
  "ing" = token

Why? LLMs need to handle:
- Punctuation: "!" = 1 token
- Special characters: "@" = 1 token
- Multiple languages: varies
- Code: brackets, semicolons = tokens

Flexible tokenization = handle anything
```

### 8.2 Why Tokens Matter in Resume Screening

```python
# From src/llm_integration.py
"max_tokens": 4096  # Response limit

Why?
- Resume: ~2000 tokens
- Prompt template: ~300 tokens
- Response (JSON): ~200-500 tokens
- Total: ~2500 tokens

Cost calculation:
- Input: 2000 tokens × $0.02/M = $0.00004
- Output: 300 tokens × $0.10/M = $0.000003
- Total per resume: ~$0.00004 (0.004 cents!)
```

**Key insight**: Tokens = the unit of cost and computation

---

## 9. Prompts & Prompt Engineering (20 minutes)

### 9.1 What is Prompt Engineering?

**Definition**: The art of writing instructions for LLMs to get good outputs

**Bad Prompt**:
```
Extract resume.
```

**Good Prompt**:
```
Extract structured information from resume. Output as JSON:
{
  "candidate_name": "string",
  "years_experience": number,
  "skills": ["string"]
}

RESUME:
[resume text here]

Return ONLY valid JSON.
```

### 9.2 Why Prompt Engineering is Critical

LLMs are **stochastic** (probabilistic, not deterministic)

```
Same input, might get different output (due to temperature)

Bad prompt:
- Ambiguous
- Missing constraints
- No format specification
- Often fails

Good prompt:
- Clear intent
- Constraints ("do not infer", "only explicit text")
- Format specified (JSON structure)
- Usually works
```

### 9.3 Prompt Engineering Techniques

| Technique | What It Does | Example |
|-----------|-------------|---------|
| **Instruction** | Tell LLM what to do | "Extract data as JSON" |
| **Constraint** | Limit behavior | "Do not infer" |
| **Format** | Specify output structure | JSON template |
| **Few-shot** | Show examples | "Example: 'led team' means leadership" |
| **Chain-of-thought** | Ask for reasoning | "Explain your reasoning" |
| **Role-based** | Assign persona | "You are an HR expert" |

**Used in Resume Screening**: All except chain-of-thought

---

## 10. How It All Connects: Resume Screening Example

```
Python Code
    ↓
    └─→ Neural Network (Grok LLM)
        └─→ Transformer Architecture
            └─→ Self-Attention (understanding relationships)
                └─→ Language Model (next word prediction)
                    └─→ Generates JSON token by token
                        └─→ Extracts competencies from resume
                            ↓
                        You get structured data
                        Back in Python code
```

### Step-by-Step

```
1. Resume text → Python code
2. Code creates prompt (prompt engineering)
3. Prompt → API → Grok LLM
4. LLM processes through transformer layers
5. Attention mechanism understands meaning
6. Language model predicts: "next token should be {"
7. Then: "name"
8. Then: ":"
9. Then: "John Smith"
... and so on
10. Full JSON generated
11. Python code parses JSON
12. Extracts competency ratings
13. Returns structured assessment
```

---

## 11. Prerequisites You Now Have

### Must Know (Before LLMs)
- ✅ Supervised Learning (labeled data)
- ✅ Neural Networks (layers, neurons, weights)
- ✅ Deep Learning (many layers)
- ✅ Transformers (attention, relationships)
- ✅ Language Models (next word prediction)
- ✅ LLMs (scaled-up language models)
- ✅ Prompts (instructions to LLMs)
- ✅ Tokens (unit of cost/computation)

### Should Know (Nice to have)
- Temperature & randomness in predictions
- Scaling laws (bigger = better)
- Generative vs discriminative AI
- Why transformers > RNNs

### Can Learn Later (Deep dive)
- Mathematical details of transformers
- Attention matrix calculations
- Backpropagation algorithm
- Training neural networks from scratch

---

## 12. Quick Self-Assessment

Answer these without looking at guide:

**Easy**:
1. What's the difference between supervised and unsupervised learning?
2. What are the three key parts of a transformer?
3. Why do we use JSON in prompts?

**Medium**:
4. What does temperature control in language models?
5. Why are tokens used instead of words?
6. How does prompt engineering improve LLM outputs?

**Hard**:
7. Why are transformers better than RNNs for language?
8. What's the relationship between scaling law and LLM quality?
9. How does attention mechanism understand word relationships?

**Answers** (scroll down)

---

### Answers to Self-Assessment

1. **Supervised**: Has labeled examples ("X = qualified"); **Unsupervised**: No labels, finds patterns
2. **Three parts**: Embeddings, Attention, Feed-forward
3. **JSON**: Structured output that's easy to parse and validate in code
4. **Temperature**: Controls randomness (0.3 = deterministic, 1.0 = creative)
5. **Tokens**: More flexible than words (handle punctuation, multiple languages, code)
6. **Prompt Engineering**: Clear instructions + constraints + format = better outputs
7. **Transformers**: Can see all word relationships at once (attention); RNNs read left-to-right
8. **Scaling Law**: More parameters + more data + more training = better quality
9. **Attention**: Learns which words relate to which (John ↔ he, Mary ↔ she)

---

## 13. Learning Path: Foundation → LLMs

```
Week 1: Concepts
├─ Day 1: ML Basics (supervised learning concepts)
├─ Day 2: Neural Networks (layers, weights, activation)
├─ Day 3: Deep Learning (why many layers matter)
├─ Day 4: Transformers (attention mechanism)
└─ Day 5: Language Models (next word prediction)

Week 2: Applied
├─ Day 6: LLMs in General (scaling, capabilities, limitations)
├─ Day 7: Prompts & Prompt Engineering (how to use LLMs)
└─ Day 8: Resume Screening Project (see it all in action)

Result: You understand LLMs deeply, not just "magic"
```

---

## 14. Resources for Deeper Learning

### YouTube Channels
- **3Blue1Brown**: Neural networks explained beautifully
- **Andrej Karpathy**: Deep learning fundamentals
- **Jeremy Howard**: Practical deep learning
- **StatQuest**: Machine learning concepts

### Websites
- **fast.ai**: Free deep learning course
- **DeepLearning.AI**: Comprehensive AI courses
- **Hugging Face**: Practical transformer guides

### Papers (Medium Difficulty)
- "Attention is All You Need" (2017) - Introduces Transformers
- "Language Models are Unsupervised Multitask Learners" (2019) - Why LLMs work

### Books
- "Deep Learning" by Goodfellow, Bengio, Courville (comprehensive)
- "Grokking Deep Learning" by Trask (intuitive)

---

## 15. Key Takeaways

### You Now Understand:
✅ ML learns from data, not hard-coded rules  
✅ Neural networks are inspired by brains but mathematical  
✅ Deep learning = many layers learning hierarchical patterns  
✅ Transformers use attention to understand relationships  
✅ Language models predict next word (over and over)  
✅ LLMs are just really big language models  
✅ Prompts tell LLMs what to do  
✅ Tokens are units of computation and cost  

### Before LLMs, You Needed to Know:
✅ Supervised Learning (use labeled data)  
✅ Neural Network basics (layers, weights)  
✅ Deep Learning (many layers beat few layers)  
✅ Transformers (attention > sequential reading)  
✅ Language models (probability distributions over words)  

### Now You're Ready For:
✅ Understanding how `src/llm_integration.py` works  
✅ Why we use `temperature=0.3` for extraction  
✅ Why prompts are structured with JSON templates  
✅ How to modify and extend the LLM components  
✅ Full LLM learning guides in this project  

---

## 16. Next Steps

1. **Solidify these concepts** (1-2 hours)
   - Read this guide again
   - Watch one 3Blue1Brown video on neural networks

2. **See it in action** (30 min)
   - Run: `python -m src.main --demo`
   - Look at `src/llm_integration.py`
   - Trace how prompts are created

3. **Start LLM Learning** (pick a path)
   - Quick: Read `LLM_CHEAT_SHEET.md` (5 min)
   - Proper: Follow `LLM_LEARNING_ROADMAP.md` (12 days)
   - Reference: Use `LLM_CONCEPTS_GUIDE.md`

4. **Build confidence** (practice)
   - Modify a prompt in `src/llm_integration.py`
   - Test with `python -m src.main --demo`
   - See your changes in action

---

## Summary Table: Your Learning Path

| Step | Concept | Time | Purpose |
|------|---------|------|---------|
| 1 | ML Basics | 30 min | Know that models learn from data |
| 2 | Neural Networks | 45 min | Understand the architecture |
| 3 | Deep Learning | 30 min | Why many layers matter |
| 4 | Transformers | 45 min | How language is understood |
| 5 | Language Models | 30 min | How text is predicted |
| 6 | LLMs | 30 min | Scaling to billions of parameters |
| 7 | Prompts | 20 min | How to use LLMs |
| 8 | Tokens | 20 min | Unit of computation |
| **Total** | **All Prerequisites** | **~4 hours** | **Ready for LLM Deep Dive** |

---

**You now have a solid foundation!** Move on to `LLM_CHEAT_SHEET.md` or `LLM_LEARNING_ROADMAP.md` to start using LLMs in the resume_screening project.

---

**Created**: December 2025  
**For**: Python developers new to AI/ML/GenAI  
**Next**: LLM_LEARNING_RESOURCES_INDEX.md
