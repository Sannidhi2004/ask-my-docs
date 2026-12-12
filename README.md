<div align="center">

# 📄 Ask My Docs

**Ask questions about SEC 10-K annual reports and get answers that cite the filing, or an honest "I don't know".**

[![CI](https://github.com/Sannidhi2004/ask-my-docs/actions/workflows/ci.yml/badge.svg)](https://github.com/Sannidhi2004/ask-my-docs/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10+-3776ab)
![License](https://img.shields.io/badge/framework-none%20(plain%20Python)-informational)

**[Live demo](https://ask-my-docs-jp2y.onrender.com/)** (free tier: the first load after idle takes about a minute) · [Quick start](#-run-it-locally) · [How it works](#how-it-works) · [Results](#results) · [API](#api) · [CI and Jenkins](#continuous-integration) · [Deploy](#deployment)

</div>

Current corpus: **JPMorgan Chase Form 10-K, fiscal year 2025** (about 1,460 chunks). Built without a RAG framework, so every stage (parsing, chunking, retrieval, fusion, prompting, citation checking, evaluation) is visible code.

| | |
|---|---|
| 🔎 **Hybrid retrieval** | BM25 keyword search + bge-small vector search, merged with weighted reciprocal rank fusion |
| 📌 **Grounded answers** | Cites `[n]` passages with page numbers and links to the filing; refuses when the filing has no answer |
| 🧪 **Measured** | 44-question golden set, Hit@k / MRR, LLM judge, and a CI quality gate |
| 💬 **Chat UI** | Sidebar with new chats, saved history and pinned chats (stored in your browser) |
| 🐳 **Reproducible** | Run with Python or with Docker; CI on GitHub Actions and a Jenkinsfile |

## How it works

```
OFFLINE (python -m src.chunk, src.index)

  SEC EDGAR  -->  download  -->  parse HTML  -->  sections + pages  -->  chunks (250 tok, 50 overlap)
  (sources.yaml)  (idempotent)   (tables kept     (Item 1A, Item 7,       + metadata: section, page,
                                  row by row)      page footers)           accession, url
                                                                              |
                                          +-----------------------------------+
                                          v                                   v
                                  bge-small embeddings                  BM25 keyword index
                                  -> Chroma (cosine)                    (numbers kept whole)

ONLINE (python -m src.answer, or the web app)

  question --> vector search (top 30) --+
          \--> BM25 search   (top 30) --+--> weighted reciprocal rank fusion (BM25 x3) --> top 6 chunks
                                                                                              |
  answer + cited sources  <--  keep only the [n] the answer used  <--  Gemini (temperature 0)  <--  numbered,
                                (invented numbers dropped,                                          labelled passages
                                 refusal detected)                                                  + grounding prompt
```

## Results

Measured on a hand-built golden set of 44 questions (17 figures, 10 section lookups, 8 comparisons, 7 questions that should be refused, 2 partly answerable). A retrieved chunk counts as relevant if it contains the question's evidence string. See [eval/](eval/).

**Retrieval** (37 answerable questions, 250-token chunks):

| Mode | Hit@5 | Hit@10 | MRR | Latency/query |
|---|---|---|---|---|
| Vector only (bge-small) | 0.54 | 0.62 | 0.37 | 43 ms |
| BM25 only | 0.73 | 0.78 | 0.57 | 3 ms |
| **Hybrid, BM25 weighted 3x (default)** | **0.68** | **0.81** | **0.54** | 43 ms |
| Hybrid + cross-encoder rerank (MS MARCO MiniLM) | 0.54 | 0.59 | 0.39 | 1,841 ms |

What the measurements changed:
- **Cleaning the BM25 query** (dropping words like "what", "was", "JPMorgan", "Chase", which match almost every chunk): Hit@5 0.46 to 0.68 at 450 tokens.
- **Chunk size 450 to 250 tokens:** improved every mode that doesn't use the reranker (BM25 Hit@5 0.68 to 0.73, vector 0.43 to 0.54).
- **Reranking made results worse** with the small general-purpose cross-encoder (it was trained on web passages, not financial tables) and cost about 1.8 s per query, so it is implemented but off by default. A larger reranker could not be evaluated: its model download stalled.
- **Why hybrid and not BM25 alone:** BM25 is slightly better at the top ranks, but hybrid has the best recall at 10 and covers questions phrased differently from the filing's text. With only 37 questions, a one-or-two-question difference is noise, so this is a judgement call, documented in `notes.md`.
- By question type, section questions are nearly solved (Hit@5 0.90-1.00); **figure questions are the weak spot (about 0.65)**.

**Answer quality** (LLM judge, Gemini; 44 questions):

| Metric | Result |
|---|---|
| Answers judged correct (37 answerable) | 31/37 = **0.84** |
| ...when the evidence was in the retrieved chunks | 25/25 = **1.00** |
| Retrieval found the evidence in the top 6 | 26/37 = 0.70 |
| Faithful (every claim supported by the passages), of answered | 31/31 = 1.00 |
| Answers that carry citations | 31/31 = 1.00 |
| Wrongly refused (answerable but declined) | 6/37 = 0.16 |
| Unanswerable questions correctly refused | 7/7 = 1.00 (6/7 before a bug fix, see below) |
| By type, correct | section 10/10, partial 2/2, figure 14/17, comparison 5/8 |
| Latency, retrieval + generation | median 1.0 s, max 3.0 s |

How to read this: **when retrieval finds the evidence the answer is right every time (25/25); every failure is a retrieval failure** (the model then correctly says it cannot find the answer, instead of guessing). Of the 6 wrong refusals, 5 never retrieved the evidence and 1 (shares outstanding, q035) did retrieve it but the model declined, probably because a table row such as `Common shares at period-end | 2,696.2 | 2,797.6 | 2,876.6` has lost its `2025 | 2024 | 2023` header, so the years are ambiguous. That is the table-header problem again.

What the evaluation caught: one refusal question (Bitcoin holdings) was reported as *answered with 6 sources*, because the model had appended citations to its refusal sentence and the exact-match check missed it. Detection now strips citations first, a regression test covers it, and the 7 refusal questions were re-run (7/7). Run `python eval/run_answers.py` to reproduce; the judge is Gemini (`gemini-3.5-flash-lite`), 37 judged answers, so one question is about 3 percentage points.

## 🚀 Run it locally

You need a free **Gemini API key** from [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and a contact string for the SEC (`"Your Name your@email"`), which the SEC requires in every download request. No GPU is needed.

First, in any case:

```bash
git clone https://github.com/Sannidhi2004/ask-my-docs.git && cd ask-my-docs
cp .env.example .env        # then edit .env: set GEMINI_API_KEY and SEC_USER_AGENT
```

### Option A: with Docker (one command, nothing to install but Docker)

The image downloads the filing, builds the index and bakes it in, so the first build takes about 5 minutes and later starts take seconds.

```bash
docker build --build-arg SEC_USER_AGENT="Your Name you@example.com" -t askmydocs .
docker run --rm -p 7860:7860 --env-file .env askmydocs
```

Open **http://localhost:7860**. Stop with `Ctrl+C`.

> **WSL note:** if Docker Desktop is also installed, `docker` may resolve to the Windows CLI. Use `/snap/bin/docker` (snap install) or enable WSL integration in Docker Desktop.

### Option B: without Docker (Python virtual environment)

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate                 # Windows: .venv\Scripts\activate (re-run in every new terminal)

pip install -r requirements.txt

export SEC_USER_AGENT="Your Name your@email"        # or put it in .env
python scripts/download_data.py           # fetch the filing(s) in sources.yaml -> data/raw/
python -m src.chunk                       # parse + chunk -> data/chunks.jsonl
python -m src.index                       # embed + store in Chroma (a minute or two on CPU; the ~130 MB ONNX model downloads on first run)

uvicorn src.api:app --port 8000           # start the web app
```

Open **http://localhost:8000**. After the first setup, only the last command (inside the activated venv) is needed.

### Other ways to use it

```bash
python -m src.answer "What was JPMorgan's net interest income in 2025?"   # command line
python -m src.search "CET1 ratio" -k 3                                   # compare retrieval modes side by side
```

### Using the web app

- **Ask** a question, or click an example. Answers show `[n]` citations and a Sources list linking to the filing.
- **Sidebar:** `+ New chat` starts a fresh conversation; every chat is saved and titled from its first question. Use ☆ to **pin** a chat to the top, ✕ to delete it.
- History lives in your browser's local storage (private to you, cleared if you clear site data). Each question is answered independently; earlier questions are not fed back as context.

### Troubleshooting

| Symptom | Fix |
|---|---|
| `Set SEC_USER_AGENT first` | Export `SEC_USER_AGENT="Name email"` before `download_data.py` (the SEC rejects anonymous requests) |
| SEC returns `403` | The contact string must look like a real contact (name and email); placeholders or noreply addresses may be rejected |
| `503` from `/ask` | Gemini key missing/invalid or rate-limited; check `.env` and wait a minute |
| First run is slow | The embedding model (~130 MB) downloads once, then it is cached |
| `container name "/ask" is already in use` | A previous run was force-killed: `docker rm -f ask`. Press `Ctrl+C` once and wait for a clean stop |
| Memory errors on a small host | The service needs about 375 MiB; use a host with at least 512 MB |
| `docker: permission denied` | Add yourself to the `docker` group and restart the Docker service |

## Evaluation and tests

```bash
python -m pytest                       # unit tests (LLM and retriever are faked; no key or network)
python eval/validate_golden.py         # every golden question's evidence exists in the indexed filing
python eval/run_retrieval.py           # Hit@k / MRR / latency for vector, bm25, hybrid, rerank
python eval/run_answers.py             # full pipeline + LLM judge: correctness, faithfulness, refusals
python eval/gate.py                    # CI gate: exit 1 if retrieval falls below eval/thresholds.json
```

### Continuous integration

**GitHub Actions** (`.github/workflows/ci.yml`): on every push, run the tests, then rebuild the corpus and index from scratch and run the retrieval gate. Add the repository secret `SEC_USER_AGENT` ("Name email"). The answer-level judge is not in CI because it needs an API key and is rate-limited; run it locally before releases.

**Jenkins** (`Jenkinsfile`, `jenkins/`): the same stages (setup, unit tests, build corpus and index, quality gate) as a declarative pipeline, with test results and a gate report archived. Run Jenkins locally for free in Docker:

```bash
cd jenkins
JENKINS_ADMIN_PASSWORD=choose-one SEC_USER_AGENT="Your Name you@example.com" docker compose up --build -d
```

Open **http://localhost:8080** (user `admin`), open the `ask-my-docs` job and click **Build Now**; use *Stages* for the stage view. The job, the admin user and the credential are created automatically from `jenkins/casc.yaml`. Jenkins needs a server to run on, so for real use the hosted option is GitHub Actions.

**Caveats about the evaluation:** 44 questions is small, so differences of one or two questions are noise. Expected answers were checked against the filing text by Claude, not independently by a human (see `verified_by` in `eval/golden.jsonl`). The LLM judge is the same model family as the generator, so it can be lenient. Treat the numbers as a regression signal, not ground truth.

## API

`POST /ask` with `{"question": "..."}` returns `{"answer", "refused", "sources": [{"number", "label", "url"}], "latency_ms"}`. `GET /health` for liveness; `GET /` serves the web UI.

- Models, Chroma and the BM25 index load once at startup.
- Rate limit: 6 questions per minute per IP and 300 per day overall (in-memory, so per process; a multi-instance deployment would use Redis).
- LLM failures return a generic 503 (no internal details leak), bad input returns 422, and every request is logged with latency and whether the answer was a refusal.

## Deployment

The `Dockerfile` bakes the corpus and index into the image, so the container starts in seconds and needs no volume. Built and tested locally (1.1 GB image; answers questions through the container).

**Render (free tier, 512 MB):** the service uses ONNX embeddings (no PyTorch) and measured **375 MiB** under a hard 512 MB limit. Steps: push this repo to GitHub, then in the Render dashboard choose **New > Blueprint**, select the repo (it reads `render.yaml`), and enter `GEMINI_API_KEY` and `SEC_USER_AGENT` ("Name email") when asked. Environment variables on Render are private. Free services sleep after 15 minutes idle and take about a minute to wake up.

**Hugging Face Spaces (Docker SDK):** also supported: create a Docker Space, set the secret `GEMINI_API_KEY` and the variable `SEC_USER_AGENT` (variables on a public Space are readable by others), then `HF_TOKEN=hf_... scripts/deploy_space.sh <user>/<space>`. The app listens on port 7860. Fly.io works the same way (they set `$PORT`). Keep the rate limits and set a spending cap on the API key.

## Key decisions

- **No framework.** Plain Python keeps every stage inspectable; LangChain or LlamaIndex would hide the parts worth understanding.
- **Structure-aware chunking.** Chunks never cross a 10-K Item boundary, and page numbers come from the printed footers so citations match the document. In this filing the MD&A and financial statements sit after "Item 15", so they are relabelled as Items 7 and 8 using the page ranges the filing itself states.
- **Tables as rows.** Each table row becomes one `label | value | value` line, so numbers stay attached to their labels.
- **Hybrid retrieval, BM25-weighted.** Financial questions are full of exact figures and terms where keyword search beats embeddings; embeddings help with paraphrase.
- **Grounded prompt as a versioned file** (`prompts/answer_v1.txt`): use only the numbered passages, cite `[n]`, and reply with one fixed refusal sentence when evidence is missing. The code keeps only sources the answer actually cited and discards citation numbers that were never provided.
- **A citation is not proof.** It shows which passage the model relied on; the faithfulness check in `eval/run_answers.py` is what tests whether the passage supports the claim.

## Known limitations

- **Figure questions still miss** the top 5 results about a third of the time: tables are chunked without their headings, so a row like `Total assets | 4,424,900` loses its context. Next steps: repeat table headers and a context line in each chunk, and add the FY2024 filing and a second bank.
- One filing, one company. The comparison questions are within-filing (2025 vs 2024 columns), not across filings.
- The free Gemini tier rate-limits the evaluation and, per Google's terms, may use prompts to improve its products (acceptable for public SEC data, not for private documents).
- In-memory rate limiting, no authentication, no persistent query log.
- Token counts use OpenAI's tokenizer as an approximation of the embedding model's.

## Project layout

```
sources.yaml              filings to download (company, year, accession, filename, url)
scripts/download_data.py  polite, idempotent SEC downloader
src/parse.py              HTML -> text (tables row by row) -> sections
src/chunk.py              text -> chunks with section/page metadata -> data/chunks.jsonl
src/embed.py, index.py    embedding model; build the Chroma index
src/retrieve.py           vector search
src/bm25.py               keyword search (query cleaned of stopwords)
src/rerank.py             optional cross-encoder reranking
src/search.py             vector | bm25 | hybrid (weighted RRF, default) | rerank
src/llm.py                one generate() call; Gemini or Ollama via LLM_PROVIDER; retries with backoff
src/answer.py             retrieve -> grounded prompt -> answer + cited sources
src/api.py, static/       FastAPI app and single-page UI (sidebar with chat history and pinning)
prompts/answer_v1.txt     the versioned system prompt
eval/                     golden.jsonl, run_retrieval.py, run_answers.py, gate.py, thresholds.json
tests/                    unit tests
Dockerfile                image with the corpus and index baked in
Jenkinsfile, jenkins/     Jenkins pipeline and a local Jenkins-in-Docker setup
scripts/deploy_space.sh   publish to a Hugging Face Space
notes.md                  detailed build log: what was done, why, what went wrong
PROJECT_GUIDE.md          project rules, roadmap, learning notes
```
