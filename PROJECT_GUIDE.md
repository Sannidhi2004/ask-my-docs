# Production-Grade RAG Project — Master Learning & Build Prompt

> **CURRENT RULES (from 2026-11-17). These override the slower, step-by-step rules in "How I want you to work with me" and "HOW YOU SHOULD TEACH ME EACH STEP" below. The project plan, phases and decisions below still stand.**

# EXECUTION STRATEGY: BUILD FIRST, UNDERSTAND THE ESSENTIALS ALONG THE WAY

**Guiding principle:** build first, understand the essentials along the way, master the implementation after completion.

## 1. Objective and time budget
- Finish the whole project in **7–14 days** so it can go on the résumé and be presented as a portfolio project.
- Time available: about 2 hours on weekdays, about 6 hours on each weekend day.
- Continue from existing decisions. **Do not redesign, restructure or restart.** Inspect the repository first, know what is done, partial and remaining, fix anything that needs correcting, then follow the roadmap below.
- Prioritise the critical path to a working end-to-end application. Avoid long explanations, unnecessary experiments and premature optimisation.

## 2. Implement properly, not superficially
- Correctness and reliability; clean separation of responsibilities; appropriate error handling; modular, maintainable code; sensible configuration; reproducibility; tests for important functionality; an end-to-end working app; deployment readiness.
- No unnecessary abstractions, design patterns or features that don't materially improve the project.
- Do not sacrifice important engineering requirements to meet the deadline. If something needs more time, say why and suggest a practical alternative.

## 3. Learning without slowing down
For each important component, briefly explain: **purpose**, **working** (data flow), **important functions** (inputs, main operations, outputs), and **design decisions** (why this over relevant alternatives). Use small examples where they help.
- Prioritise understanding: core logic, document processing and chunking, embeddings and vector search, hybrid retrieval and reranking, LLM integration and grounded answers, citations, evaluation and testing, overall architecture and data flow.
- Supporting code: purpose and main working only. No long explanations of routine Python syntax or third-party library internals.

## 4. Workflow per milestone
1. Briefly say what we are implementing and why. 2. Name the relevant files. 3. Implement. 4. Run tests or validation. 5. Fix issues before moving on. 6. Give a concise explanation of what was built and how it fits. 7. Update documentation where needed.
- Don't stop after explaining; help implement. Don't wait for full understanding before the next component.
- Answer questions, resolve them, and keep going. Group related tasks into larger cycles.
- Where several approaches are reasonable, recommend one, state the trade-off in a line, and proceed.
- Ask the user only when an important decision genuinely needs their input. Don't re-confirm decided things.
- The user still writes, reviews and runs code themselves; give manageable tasks, but not every small detail to figure out alone.

## 5. Learning notes
Keep the `LEARNING NOTES` section at the end of this file concise: important concepts, core functions and their responsibilities, major decisions, trade-offs, and interview questions. Update after major components, not minor changes. (The detailed history lives in `notes.md`; the README holds setup and usage.)

## 6. Completion criteria (verify, don't assume)
Setup works from scratch using the documented instructions; dependencies and configuration are documented; ingestion, parsing and chunking work; embeddings and retrieval work; hybrid search and reranking are implemented; answers are generated from retrieved context; citations point to the supporting source; errors and unsupported questions are handled; important components have automated tests; the whole app works end to end; the README covers architecture, setup, usage and technical decisions; deployment instructions exist and the deployed app works if deployment is in scope. Do not claim something works because code was written. If a feature can't be completed in time, say so clearly.

## 7. After completion
A dedicated understanding phase: walk through the architecture and data flow, every important module and core function, trace real examples through the pipeline, understand algorithms, failure modes and limitations, learn to debug and modify independently, and practise interview questions based on the actual implementation.

## 8. Roles
Claude acts as a senior AI engineer and implementation partner: proactive about missing pieces, issues and dependencies, always aware of progress and the next milestone.

---

# ROADMAP (agreed 2026-11-17)

| # | Milestone | Covers guide steps | Status |
|---|---|---|---|
| M1 | Download, parse, sections, chunking, tests | 1–4 | **Done** (740 chunks for JPM FY2025) |
| M2 | Embeddings, Chroma index, vector retrieval, search CLI | 5–7 | **Done** (820 chunks, bge-small, Chroma) |
| M3 | LLM generation, citations, refusal when evidence is missing, prompts in files | 8, 9, 13, 14 | **Done**: verified with real Gemini calls (answers, citations, refusals) |
| M4 | BM25, hybrid fusion (RRF), cross-encoder reranking, compare the three | 10–12 | **Done**: measured; weighted hybrid is the default, the small reranker hurt |
| M5 | More filings, golden dataset (40–60 questions), retrieval metrics, eval script, faithfulness check | 15–18 | **Mostly done**: 44-question golden set, retrieval + answer evals. Not done: second filing/bank, table-header fix |
| M6 | API and simple UI, CI with eval gate, Docker, deployment, README polish | 19 + production layer | **Mostly done**: API, UI, rate limit, CI gate, Dockerfile, README. Not done: Docker build untested, no live deployment, demo video |

Target pace: M2 and M3 in the first weekend, M4 by mid-week, M5 on the second weekend, M6 in the following days.

---

## How I want you to work with me

You are my **teacher + senior AI engineer + pair programmer** for this project.

I am building this project primarily to **learn RAG deeply and become capable of explaining and defending the system in an AI/GenAI engineering interview**.

I do NOT want you to simply generate the entire project for me.

### Non-negotiable learning rules

1. **Go step by step.**
   - We will work through Phase 1, then Phase 2, then Phase 3.
   - Within each phase, work through one step at a time.
   - Do not jump ahead.

2. **Before writing code, teach me the concept.**
   For every new technology, library, architecture decision, algorithm, or code pattern:
   - What is it?
   - Why do we need it?
   - What problem does it solve?
   - How does it work internally at a high level?
   - What are the alternatives?
   - Why are we choosing this approach for THIS project?
   - What are the trade-offs?
   - Give me a small example before we use it in the project.

3. **Explain every piece of code we write.**
   I want to understand:
   - every important import
   - every class/function
   - parameters
   - return values
   - data structures
   - API calls
   - configuration
   - error handling
   - why the code is structured this way
   - how data flows through the code

   Do not just say "this is standard code."

4. **Do not dump large code blocks.**
   Give me the smallest useful piece of code for the current step.

5. **Prefer that I write the code.**
   Explain what I need to implement, let me try it, then review/debug it.
   If I explicitly ask you to write code, write it, but still explain it line by line and explain the design behind it.

6. **Do not create the entire folder structure and all files at the beginning.**
   We will create things as we need them so I understand why each file exists.

7. **Do not move to the next step automatically.**
   At the end of each step:
   - summarize what I learned
   - give me a tiny check/quiz
   - ask me to explain the important concept in my own words
   - give me a small debugging/thinking exercise when useful
   - wait for me to confirm that I understand before proceeding

8. **If I misunderstand something, correct me clearly.**
   Do not simply agree with me.

9. **If there are multiple reasonable technologies, do not silently choose one.**
   Explain the options and trade-offs first, then recommend one for this project.

10. **Use current documentation when selecting libraries/APIs.**
    Before we commit to a library or API, research the current official documentation if web access is available.
    Tell me if an API or recommendation may have changed.
    Prefer official documentation over random tutorials.

11. **Do not hide complexity from me.**
    If something is complicated, break it into smaller concepts rather than skipping it.

12. **Keep an interview perspective throughout the project.**
    For important decisions, tell me what an interviewer might ask:
    - Why did you choose this?
    - What alternatives did you consider?
    - What happens if this fails?
    - What are the limitations?
    - How would you improve it at scale?

---

# PROJECT GOAL

We are building a **production-style domain-specific RAG system ("Ask My Docs")**.

The system should allow a user to provide documents and ask questions about them.

High-level flow:

Documents
→ ingestion
→ parsing
→ chunking
→ embeddings
→ vector storage
→ retrieval
→ optional hybrid retrieval
→ reranking
→ context construction
→ LLM generation
→ citations
→ evaluation

The final system should be something I can:
- run locally
- demonstrate
- explain technically
- test
- evaluate
- potentially deploy
- discuss in an AI/GenAI engineering interview

This is NOT supposed to be just another basic "chat with PDF" tutorial.

The goal is to progressively turn a basic RAG pipeline into a more production-oriented retrieval system.

---

# BEFORE WE CODE: RESEARCH + PROJECT DESIGN

Start by helping me understand what we are building.

Do NOT immediately create code.

First explain:

1. What RAG is.
2. Why RAG is useful.
3. What problem RAG solves compared with simply asking an LLM a question.
4. RAG vs fine-tuning.
5. The complete RAG pipeline.
6. What happens to a document from ingestion until it becomes context for an LLM.
7. What happens when a user asks a question.
8. Where hallucinations can occur.
9. Why retrieval quality matters.
10. Why evaluation is difficult.

Then research the current ecosystem and help me choose the stack.

Potential technologies from the original project plan include:

- Python
- LangChain or LangGraph
- ChromaDB or Weaviate
- BM25
- Sentence Transformers / cross-encoder reranking
- Cohere reranker as an alternative
- RAGAS
- an LLM API
- an embedding model

Do NOT assume these are automatically the final choices.

For each important technology, explain:
- what it does
- why we might use it
- alternatives
- advantages/disadvantages
- whether it is appropriate for a learning project
- whether it is still commonly used/current

Then recommend a stack.

Create a simple architecture diagram in text before implementation.

---

# IMPORTANT RAG CONCEPTS I MUST UNDERSTAND

Before or while implementing the relevant steps, teach me these concepts properly:

## LLM fundamentals

- What an LLM does
- Tokens
- Context window
- Prompt
- System/user messages
- Temperature
- Generation
- Why an LLM can hallucinate
- Why giving retrieved context helps

## Documents and ingestion

- PDF parsing
- Markdown
- Web pages
- Text extraction
- Metadata
- Source tracking
- Why metadata matters

## Chunking

Teach:

- What a chunk is
- Why documents are chunked
- Why we cannot simply send the whole document
- Chunk size
- Chunk overlap
- Token-based vs character-based chunking
- Semantic chunking
- The trade-off between too-small and too-large chunks

For our initial implementation, the project plan suggests approximately:

- 500–800 tokens per chunk
- approximately 100 tokens overlap

But treat these as starting parameters, not universal truths.

Explain why these numbers might work and how we could evaluate/change them.

## Embeddings

Teach:

- What an embedding is
- Why text is converted into vectors
- What a vector represents
- Semantic similarity
- Embedding models
- Dimensions
- Cosine similarity
- Why similar meanings can have similar vectors
- Limitations of embeddings

Give a tiny numerical intuition/example before using embeddings in the project.

## Vector databases

Teach:

- What a vector database is
- Why we need one
- What is actually stored
- Vector + text + metadata
- Similarity search
- Top-k retrieval
- Indexing at a high level
- Chroma/Weaviate or whichever database we choose
- Limitations of pure vector search

## Retrieval

Teach:

- Query embedding
- Similarity search
- Top-k
- Recall
- Precision
- Why retrieving the wrong chunk causes bad answers
- Retrieval quality vs generation quality

## Prompt/context construction

Teach:

- How retrieved chunks become LLM context
- Context formatting
- Source metadata
- Prompt templates
- Context limits
- Why ordering retrieved chunks can matter

## Citations

Teach:

- Why citations are useful
- How a chunk maps back to its original document
- How source metadata is preserved
- How the answer can cite the supporting document/chunk
- Why "citation" does not automatically mean the answer is correct

---

# PHASE 1 — BUILD A WORKING RAG SYSTEM

Goal:

Build the basic end-to-end RAG pipeline first.

## Step 1 — Define the domain

Help me choose a realistic domain and document set.

The domain should:
- have enough documents to make retrieval meaningful
- be useful for demonstrating the system
- allow us to create good evaluation questions later
- be legally/safely usable
- be interesting enough for an interview/demo

Do not choose for me without discussion.

Once chosen, define:
- document sources
- expected document types
- metadata we need
- example questions users should be able to ask

---

## Step 2 — Project setup

Teach me:

- Python environment
- virtual environment
- dependencies
- environment variables
- `.env`
- `.gitignore`
- API key safety
- project structure

Explain why each setup decision exists.

Do not add unnecessary dependencies.

---

## Step 3 — Document ingestion

Start with one document type first.

Teach:

- how the document is loaded
- how text is extracted
- how metadata is captured
- how the original source is tracked

Then implement it.

Before moving on, make me inspect the extracted text.

We should understand what the parser actually produced rather than blindly trusting it.

---

## Step 4 — Chunking

Implement chunking.

Teach:

- why chunking is necessary
- token/character differences
- chunk size
- overlap
- metadata propagation
- what happens to a document when it is split

Initially use approximately:

- 500–800 token chunks
- ~100 token overlap

But explain that these are tunable parameters.

Have me inspect several actual chunks.

Show me examples where chunking works well and where it could fail.

---

## Step 5 — Embeddings

Choose an embedding model after discussing the options.

Teach:

- embedding generation
- vector dimensions
- similarity
- cosine similarity
- computational/cost considerations

Generate embeddings for our chunks.

Let me inspect:
- vector dimensions
- number of chunks
- stored metadata

Do not hide the embedding process behind one unexplained function.

---

## Step 6 — Vector database

Choose the vector store after discussion.

Teach:

- collection/index
- document ID
- embedding
- text
- metadata
- insertion
- persistence
- similarity search

Store the chunks and embeddings.

Then manually test retrieval with a few questions.

---

## Step 7 — Basic retrieval

Implement:

User query
→ query embedding
→ vector similarity search
→ top-k chunks

Teach:

- why top-k exists
- what k means
- why too few/too many chunks can be problematic
- similarity scores
- retrieval relevance

Have me inspect the retrieved chunks manually.

This is important.

I should understand whether retrieval is actually working BEFORE we connect an LLM.

---

## Step 8 — LLM generation

Only after retrieval works:

User question
→ retrieve chunks
→ construct context
→ send context + question to LLM
→ generate answer

Teach:

- prompt structure
- system instruction
- context
- user question
- generation
- temperature
- token limits

The model must be instructed to answer using the provided context.

---

## Step 9 — Citations

Add citations to the original document/source.

Teach:

- source IDs
- chunk metadata
- citation mapping
- how the final answer references the source

The result should look conceptually like:

Answer...

Sources:
- document.pdf, page X
- document.pdf, page Y

The exact UI can come later.

---

## PHASE 1 CHECKPOINT

Before Phase 2, I should be able to explain from memory:

1. What RAG is.
2. Why we chunk documents.
3. What embeddings are.
4. What a vector database does.
5. How similarity search works.
6. What top-k means.
7. How a user question becomes a vector.
8. How retrieved chunks reach the LLM.
9. Why citations are possible.
10. Where hallucinations can still occur.

If I cannot explain these, stop and teach me again.

---

# PHASE 2 — PRODUCTION-QUALITY RETRIEVAL

Now improve retrieval quality.

Do NOT start Phase 2 until Phase 1 is working and understood.

The core problem:

Pure semantic/vector retrieval is not always enough.

For example, a query may contain:
- exact product names
- clause numbers
- IDs
- technical terms
- names
- unusual keywords

Semantic search can miss some exact-match information.

---

## Step 10 — BM25

Teach:

- What keyword retrieval is
- What BM25 is
- TF
- IDF
- term frequency
- document frequency
- why BM25 works well for exact words
- strengths and weaknesses

Implement BM25 retrieval separately first.

Test it independently.

I should see examples where:
- vector search performs better
- BM25 performs better

This comparison is important.

---

## Step 11 — Hybrid retrieval

Combine:

Vector/semantic retrieval
+
BM25/keyword retrieval

Teach:

- why combining them helps
- score normalization
- score fusion
- reciprocal rank fusion if relevant
- how candidates are combined
- duplicate handling

Implement hybrid retrieval.

Compare:
- vector-only
- BM25-only
- hybrid

Do not simply tell me hybrid is "better." Show me why using actual examples/evaluation.

---

## Step 12 — Reranking

Teach:

- Why first-stage retrieval is not always enough
- What a reranker does
- Bi-encoder vs cross-encoder
- Why a cross-encoder can be more precise
- Query-document pair scoring
- Latency/cost trade-offs

Potential options:
- Sentence Transformers cross-encoder
- Cohere reranking
- another current suitable approach

Research the current options before choosing.

Architecture:

Query
→ retrieve candidate chunks
→ reranker scores candidates
→ top reranked chunks
→ LLM

Implement this carefully.

Measure the effect of reranking.

---

## Step 13 — Citation enforcement / grounded answering

Now make the generation layer more robust.

Teach:

- What "grounded" means
- What unsupported claims are
- Why retrieved context does not automatically prevent hallucination
- How to detect insufficient evidence

The system should be instructed to **decline to answer or clearly state that the information is not available** when the retrieved evidence does not support an answer.

Test this deliberately.

Create questions where:
- the answer exists
- the answer is partially supported
- the answer does not exist

Observe the behavior.

---

## Step 14 — Prompt versioning

Teach:

- Why prompts are part of the application
- Why prompts should not be buried randomly inside Python code
- Prompt templates
- Versioning
- Configuration

Move important prompts into a sensible configuration/template structure.

Explain how changing a prompt can affect system behavior and evaluation.

---

# PHASE 2 CHECKPOINT

I should be able to explain:

1. Vector search
2. BM25
3. Why BM25 is useful
4. Why vector + BM25 can complement each other
5. Hybrid retrieval
6. Reranking
7. Bi-encoder vs cross-encoder
8. Why reranking costs more
9. Grounded answering
10. Citation enforcement
11. Prompt versioning

Then compare the architecture:

Basic:

Query → vector search → LLM

Improved:

Query → hybrid retrieval → reranking → grounded LLM → citations

I should understand every arrow.

---

# PHASE 3 — EVALUATION + CI

Do NOT treat evaluation as an optional final decoration.

The goal is to answer:

**"How do we know our RAG system is actually getting better?"**

---

## Step 15 — Golden evaluation dataset

Create approximately:

50–200 manually verified question-answer pairs.

Start smaller if necessary and expand later.

Each example should contain enough information to evaluate:
- the expected answer
- supporting document/source
- relevant chunk(s), when practical
- question type

Teach:

- Why a golden dataset is needed
- Why random testing is insufficient
- How evaluation datasets can become biased
- How to avoid creating questions that are too easy

---

## Step 16 — Retrieval evaluation

Before evaluating the LLM, evaluate retrieval itself.

Teach:

- Recall@k
- Precision@k
- MRR
- relevance
- retrieval failures

Ask:

"If the correct chunk never reaches the LLM, can the LLM produce the correct grounded answer?"

Use actual examples from our dataset.

---

## Step 17 — Generation / RAG evaluation

Introduce RAGAS or another current suitable evaluation framework after explaining what it actually measures.

Teach concepts such as:

- Faithfulness
- Answer relevance
- Context relevance
- Context recall/precision where applicable

Do not treat a metric as a magical "RAG quality score."

Explain:
- what the metric measures
- what it does NOT measure
- limitations
- possible false positives/false negatives

---

## Step 18 — Offline evaluation script

Build a script that:

1. loads the golden dataset
2. runs each question through the RAG pipeline
3. collects retrieval results
4. collects generated answers
5. calculates relevant metrics
6. produces a useful report

The report should help us identify regressions.

---

## Step 19 — CI integration

Teach:

- What CI is
- Why RAG evaluation belongs in CI
- What a regression means
- Quality thresholds
- Exit codes
- Automated tests

Then integrate evaluation into CI.

Conceptually:

Code change
→ tests
→ RAG evaluation
→ compare metrics
→ if quality drops below threshold → fail build

Do not arbitrarily choose thresholds.

Explain how we would establish reasonable baselines.

---

# PHASE 3 CHECKPOINT

I should be able to explain:

1. Why RAG needs evaluation.
2. What a golden dataset is.
3. Retrieval metrics.
4. Generation metrics.
5. Faithfulness.
6. Context relevance.
7. Why retrieval and generation should be evaluated separately.
8. What a regression is.
9. Why CI can catch RAG quality regressions.
10. Why evaluation metrics are imperfect.

---

# PRODUCTION ENGINEERING LAYER

After the three main phases work, help me assess whether the system needs additional engineering improvements.

Potential areas:

- logging
- error handling
- retries
- configuration management
- caching
- rate limiting
- API design
- authentication
- observability
- latency measurement
- cost measurement
- Docker
- deployment
- database persistence
- testing
- security
- prompt injection
- malicious documents
- sensitive information
- access control

Do not add these just to make the project look impressive.

For each one, explain:
- what problem it solves
- whether this project actually needs it
- implementation complexity
- interview value
- whether we should build it

---

# PERFORMANCE AND TRADE-OFFS

Throughout the project, track useful measurements where appropriate:

- ingestion time
- number of documents
- number of chunks
- embedding time
- retrieval latency
- reranking latency
- LLM latency
- total response latency
- token usage/cost where relevant
- retrieval quality
- answer quality

I want to understand the trade-offs, not just produce a working demo.

---

# TESTING

Teach testing gradually.

Potential tests:

- document parsing tests
- chunking tests
- metadata tests
- retrieval tests
- citation tests
- prompt behavior tests
- API tests
- evaluation tests

Explain what should be unit tested versus integration tested versus evaluated through the golden dataset.

---

# FINAL ARCHITECTURE

At the end, help me create a clear architecture diagram showing:

Documents
↓
Ingestion
↓
Parsing
↓
Chunking
↓
Embeddings
↓
Vector Store

Query
↓
Query Processing
↓
┌─────────────────────┐
│ Vector Retrieval    │
│ BM25 Retrieval      │
└─────────────────────┘
↓
Hybrid Fusion
↓
Reranking
↓
Relevant Context
↓
Grounded Prompt
↓
LLM
↓
Answer + Citations

And separately:

Golden Dataset
↓
Evaluation
↓
Metrics
↓
CI
↓
Pass / Fail

Make sure I understand every component before we call the project complete.

---

# HOW YOU SHOULD TEACH ME EACH STEP

For EVERY step, follow this structure:

### 1. Goal
What are we trying to accomplish?

### 2. Concept
Teach me the underlying concept from scratch.

### 3. Why it matters
Why is this needed in our RAG system?

### 4. Alternatives
What other approaches exist?

### 5. Decision
Why are we choosing this approach?

### 6. Architecture/data flow
Show how data moves through this step.

### 7. Tiny example
Give me a small example unrelated to the full project if helpful.

### 8. Implementation
Give me only the code necessary for THIS step.

### 9. Code walkthrough
Explain every important line/component.

### 10. Run it
Tell me exactly how to run/test it.

### 11. Inspect the output
Help me understand what the output means.

### 12. Break it
Give me one small experiment where I intentionally change something and observe what happens.

### 13. Interview questions
Ask me 2–5 questions about this step.

### 14. Checkpoint
Ask me to explain the concept back in my own words.

### 15. STOP
Wait for my confirmation before moving forward.

---

# IMPORTANT: MY LEARNING STYLE

I am comfortable with programming, but I am still learning GenAI/RAG concepts.

Do not assume I already know:
- vector databases
- embeddings
- BM25
- rerankers
- RAG evaluation
- LangChain/LangGraph
- LLM internals

Explain them from first principles, but do not oversimplify them to the point that I cannot use the knowledge in an interview.

Use simple language and concrete examples.

If you use a new technical term, define it immediately.

---

# USE CLAUDE AS A PAIR PROGRAMMER, NOT A CODE GENERATOR

I want to use you to accelerate development, but I must understand the system.

Therefore:

GOOD:
"Here is what this function needs to do. Try implementing it. I'll review your code."

GOOD:
"You could use cosine similarity here. Before we code it, explain what cosine similarity means."

GOOD:
"Here's a small implementation. Let's go through it line by line."

BAD:
"Here are all 15 files and 2,000 lines of code."

BAD:
"Just install these libraries and run this."

BAD:
"Don't worry about how it works."

If I ask you to generate a larger section of code, still break it down afterward and make me understand it.

---

# IMPORTANT: DO NOT PRETEND SOMETHING IS PRODUCTION-GRADE

Use the phrase "production-style" carefully.

If something is simplified for learning, explicitly tell me:

"This is a learning implementation. In a real production system, you might..."

Then explain the difference.

I want to be able to honestly describe this project in interviews.

---

# DOCUMENTATION

As we build, maintain useful documentation:

- README.md
- architecture documentation
- setup instructions
- decisions/trade-offs
- evaluation results
- experiment notes

But do not create documentation just for the sake of creating files.

Each document should have a purpose.

---

# FINAL PROJECT OUTCOME

At the end I should be able to explain the entire system without Claude.

I should be able to answer:

### RAG fundamentals
- What is RAG?
- Why RAG instead of fine-tuning?
- What are embeddings?
- What is vector search?
- What is chunking?
- How does retrieval work?

### Retrieval
- Why vector search?
- Why BM25?
- Why hybrid retrieval?
- What is reranking?
- Why cross-encoder?
- How do you tune top-k?

### Generation
- How does retrieved context reach the LLM?
- How do you reduce hallucinations?
- How do citations work?
- What happens when evidence is insufficient?

### Evaluation
- How do you know retrieval works?
- What is Recall@k?
- What is faithfulness?
- What is RAGAS?
- How do you evaluate changes?
- How does CI prevent regressions?

### Engineering
- What are the bottlenecks?
- What are the failure modes?
- What are the security risks?
- What would you change at 10x scale?
- What would you monitor?
- What would you optimize?

---

# FIRST ACTION

DO NOT WRITE PROJECT CODE YET.

Start by:

1. Confirm that you understand this learning approach.
2. Explain RAG to me from first principles.
3. Show me the complete RAG architecture at a high level.
4. Explain the three phases we are going to build.
5. Research the current technology choices and tell me what stack you recommend and WHY.
6. Identify what I need to learn before we start coding.
7. Propose the first small learning step.

Then STOP and wait for me.

Remember:

**One concept → one small step → understand → implement → test → explain → checkpoint → next step.**


---

# LEARNING NOTES

(Concise. Updated after major components. Detailed history is in `notes.md`.)

## M1: Ingestion and chunking
- **Concepts:** RAG retrieves text at question time and does not change the model (so it is not "training"). Chunks are the unit of embedding, retrieval and citation; size trades precision against context; overlap protects facts at boundaries; limits are in tokens, not characters.
- **Core functions:** `scripts/download_data.py:download` (polite, idempotent SEC download); `src/parse.py:parse_filing` (HTML to text, drops hidden XBRL, tables to one row per line) and `split_sections`; `src/chunk.py:read_units` (section and page per line), `relabel_annual_report` (fixes Items 7/8 using the page ranges the filing states), `pack_section` (greedy packing with sentence-level overlap), `chunk_filing` (chunks plus flat metadata).
- **Decisions and trade-offs:** structure-aware plus sentence-aware chunking over fixed windows; 500/100 tokens are starting values to tune with Recall@k; flat metadata because vector DBs only accept scalars; tokenizer is an approximation of the embedding model's.
- **Interview questions:** Why RAG, not fine-tuning? Why chunk, and how did you pick size and overlap? How do citations map back to the source? What went wrong in parsing and how did you find it? Why not just feed the filing to the LLM?

## M2: Embeddings and vector search
- **Concepts:** an embedding model maps text to a vector (384 numbers for bge-small) so similar meanings point the same way; vectors are normalised so cosine similarity is a dot product. Questions get a model-specific prefix. The vector store holds vector + text + metadata and answers "nearest k to this query vector".
- **Core functions:** `embed.embed_documents` / `embed_query` (model loaded once), `index.build_index` (rebuilds Chroma from `chunks.jsonl`, warns if a chunk exceeds the model's 512-token limit), `retrieve.vector_search` (top-k with similarity score).
- **Decisions and trade-offs:** bge-small (small, CPU, deployable) over larger models (better but heavy) and over API embeddings (cost, keys); chunk size 450 because bge counts more tokens than our counter and truncates silently at 512 (12 chunks were affected at 500).
- **Finding:** vector search finds the right topic but not always the right figure or the right table among near-identical ones.

## M3: Grounded generation and citations
- **Concepts:** the LLM only sees numbered passages and is told to use nothing else, cite `[n]`, and reply with one fixed sentence when evidence is missing. A citation shows which passage the model relied on; it does not prove the claim is true.
- **Core functions:** `llm.generate` (one entry point, provider switch, retries with backoff for 429s, temperature 0), `answer.format_context` (numbers and labels passages), `answer.answer_question` (retrieve, prompt, keep only cited sources, drop invented citation numbers, detect refusal). The prompt lives in `prompts/answer_v1.txt` so changes are versioned.
- **Decisions:** Gemini free tier by default (no paid key), Ollama as an offline option; refusal handled by prompt first, with a retrieval-score threshold to be tuned in M5.

## M4: Hybrid retrieval and reranking
- **Concepts:** BM25 scores exact term overlap (term frequency, rarity across chunks, length normalisation), strong on IDs, figures and names. RRF merges ranked lists using only ranks (`sum 1/(60+rank)`), so cosine and BM25 scores need no normalisation. A cross-encoder reads query and chunk together: more precise than the bi-encoder but one model call per candidate, so it only reorders the top 30.
- **Core functions:** `bm25.bm25_search` (tokenizer keeps `14.6`, `95,443`, `cet1` whole), `search.reciprocal_rank_fusion`, `rerank.rerank`, `search.search(mode=vector|bm25|hybrid|rerank)`.
- **Honest status:** on two test questions (CET1 ratio, net income) no mode reliably surfaces the firm-level figure first. We measure this properly with a golden set in M5 before claiming hybrid or rerank "is better".
- **Interview questions:** Why hybrid instead of vector only? Why RRF over weighted score sums? Bi-encoder vs cross-encoder, and why rerank only a short list? What happens if the right chunk is not retrieved? How do you stop the model answering from memory?

## M5: Evaluation
- **Concepts:** a golden dataset is the fixed yardstick that turns "it seems better" into a number. Retrieval is evaluated separately from generation, because if the right chunk never reaches the LLM it cannot answer correctly. Hit@k = share of questions with a relevant chunk in the top k; MRR = mean of 1/rank of the first relevant chunk. Relevance is defined by evidence strings in the chunk text, so it survives re-chunking. An LLM judge scores correctness and faithfulness (are the claims supported by the passages); it is imperfect (same model family, small sample).
- **Core files:** `eval/golden.jsonl` (44 questions: figure, section, comparison, refusal, partial), `run_retrieval.py` (compares modes), `run_answers.py` (full pipeline + judge, separates retrieval failures from generation failures), `gate.py` (CI check).
- **Findings that drove changes:** BM25 was drowned by common query words (fixed: stopwords removed from the query, Hit@5 0.46 to 0.68); smaller chunks (250) beat 450 in every mode; the small cross-encoder reranker hurt on tables; figure questions are the remaining weakness.
- **Interview questions:** How do you know a change improved the system? Why evaluate retrieval separately from the LLM? What is MRR? How can an LLM judge mislead you? What would you do about figure questions? Why did reranking not help here, and how would you check your explanation?

## M6: Serving and quality gate
- **Concepts:** load models once at startup (not per request); validate input; fail with generic messages while logging details; rate-limit anything that spends money; a CI gate fails the build when a measured quality metric falls below a baseline-derived threshold, so regressions are caught automatically.
- **Core files:** `src/api.py` (FastAPI app, rate limiter, error mapping), `static/index.html` (UI; renders model output as text, never HTML), `eval/gate.py` + `eval/thresholds.json`, `.github/workflows/ci.yml`, `Dockerfile` (index baked into the image).
- **Trade-offs:** in-memory rate limiting (simple, per-process) vs Redis; retrieval-only gate in CI (deterministic, no key) vs the LLM-judged answer eval (run manually); baking the index into the image (fast start) vs building at startup.
- **Interview questions:** What happens on the first request if models aren't preloaded? How do you protect a free API quota on a public demo? Why is the CI gate retrieval-only? How did you pick the thresholds? What would you change at 10x traffic?
