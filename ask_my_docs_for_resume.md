# Task for Claude: update my resume with a new project

I'm attaching my current resume (PDF). Please update it to add the project below. Keep everything else exactly as it is (experience, education, achievements, contact line, formatting style, one page). Return the updated resume as a one-page document I can download (Word or PDF), then list every change you made.

## Changes to make
1. **Projects section:** add the project below as the FIRST entry, with the 3 bullets and a clickable line "Live demo | Code".
2. **Professional summary:** add one sentence: "Built and deployed a retrieval-augmented generation (RAG) application with an evaluation harness and a CI quality gate."
3. **Technical skills:** add these items to the existing lines (do not remove anything):
   - Frameworks & Libraries: FastAPI
   - Databases: Chroma (vector database)
   - Cloud & DevOps: GitHub Actions
   - APIs & Engineering, Unit Testing: pytest
   - Data & AI: RAG, Embeddings, Hybrid Search (BM25 + vector), LLM Evaluation, Prompt Design
4. Keep it to **one page** (reduce font size or spacing slightly if needed; do not delete existing content).
5. Do not invent facts or numbers. Use only what is written here.

## Project entry (use this wording)

**Ask My Docs — RAG over SEC 10-K filings** — Python, FastAPI, Chroma, ONNX embeddings, Gemini, Docker, GitHub Actions, Jenkins
Live demo: https://ask-my-docs-jp2y.onrender.com/ | Code: https://github.com/Sannidhi2004/ask-my-docs

- Built a retrieval-augmented question-answering system over JPMorgan's FY2025 10-K in plain Python (no framework): structure-aware chunking with page-level citations, hybrid BM25 + vector retrieval merged by weighted reciprocal rank fusion, and grounded Gemini answers that cite sources or refuse when the filing lacks the answer.
- Built a 44-question golden set and evaluation harness (Hit@k, MRR, LLM-judged correctness and faithfulness). Query cleaning raised BM25 Hit@5 from 0.46 to 0.68; evaluation caught a refusal-detection bug. 7/7 unanswerable questions were refused, and answers were correct in 25/25 cases where retrieval found the evidence (LLM-judged).
- Shipped a FastAPI service with rate limiting and a chat UI (saved history, pinned chats); containerised with Docker, replaced PyTorch with ONNX embeddings to fit a 512 MB free host (375 MiB measured), and gated retrieval quality in GitHub Actions and Jenkins pipelines.

## Background (for context only; do not put all of this on the resume)
- Pipeline: SEC EDGAR HTML filing -> parse (tables kept row by row) -> chunks of about 250 tokens with section and page metadata (1,463 chunks) -> bge-small-en-v1.5 embeddings in Chroma + BM25 index -> hybrid retrieval (weighted reciprocal rank fusion, BM25 weighted 3x) -> top 6 passages -> Gemini answers with [n] citations or a fixed refusal sentence.
- Evaluation: 44 questions (17 figure, 10 section, 8 comparison, 7 should-refuse, 2 partial). Retrieval Hit@5 0.68, Hit@10 0.81, MRR 0.54. Answers judged correct 31/37; faithful 31/31; all answers cited.
- Honest limits: one filing; 44 questions is small; golden answers were checked by an AI, not independently by a person; the judge is the same model family as the generator; table-figure questions still miss the top 5 about a third of the time.
- Engineering: FastAPI service with per-IP rate limiting; Docker image 1.1 GB; GitHub Actions CI (tests + retrieval quality gate); Jenkinsfile pipeline run in a local Jenkins; deployed on Render's free tier.
