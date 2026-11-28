RAG from first principles
What an LLM actually does
An LLM (large language model) is a program that predicts the next token. A token is a chunk of text, roughly ¾ of an English word. It learned patterns from a huge amount of training text, and everything it "knows" is frozen into its weights (the billions of numbers learned during training).

That causes three problems:

It doesn't know your private documents. Your company handbook or your notes were never in its training data.
Its knowledge stops at a cutoff date.
It generates fluent text even when it doesn't know. It isn't looking anything up. It produces the most plausible continuation. When that continuation is plausible but false, we call it a hallucination.
The idea behind RAG
Retrieval-Augmented Generation (RAG) means that before the LLM answers, you look up relevant passages from your own documents and paste them into the prompt. The model then answers from that text instead of from memory.

An analogy: a closed-book exam versus an open-book exam. RAG makes it open-book. The student still has to find the right page and read it correctly, and both of those steps can fail.

RAG vs fine-tuning
Fine-tuning means training the model further on your data so its weights change.

RAG Fine-tuning
Changes the model? No Yes
Adding new documents Re-index them (minutes) Retrain (hours, costs money)
Can cite its sources? Yes, we know which passage was used No, knowledge is mixed into the weights
Good at Facts and knowledge Behaviour, style, format, domain vocabulary
Risk Bad retrieval leads to bad answers May still hallucinate, and knowledge goes stale
Interview one-liner: "Fine-tuning teaches the model how to behave. RAG gives it what to know at question time." The two can be combined.

What happens to a document (offline, done ahead of time)
Ingestion: load the file (PDF, Markdown, HTML).
Parsing: extract plain text, and record metadata such as filename, page number and title.
Chunking: split the text into passages of a few hundred tokens each.
Embedding: convert each chunk into a vector, a list of maybe 384 or 1024 numbers that represents its meaning. Texts with similar meanings get vectors that point in similar directions.
Storage: save the vector, the chunk text and the metadata in a vector database.
What happens when a user asks a question (online, at request time)
Embed the question into a vector with the same embedding model.
Find the top-k chunks whose vectors are closest to it (k is how many to fetch, for example 5).
Put those chunks into a prompt: instructions, then context, then the question.
The LLM generates an answer.
Attach citations, using each chunk's metadata to point back to the source file and page.
Where hallucinations can still happen
Retrieval miss: the right chunk never gets retrieved. The model then either admits it doesn't know or makes something up. This is the most common failure.
Bad chunking: the answer was split across two chunks and only half was retrieved.
Distractor chunks: similar-looking but wrong passages mislead the model.
Unfaithful generation: the right context was there, but the model added, blended or misread facts.
Parsing errors: tables, columns or headers came out garbled.
Misleading citations: a cited chunk doesn't automatically support the claim it's attached to.
Why retrieval quality matters most
The LLM can only be as good as the context it receives. If the correct chunk never reaches it, even the best model can't give a correct, grounded answer. That's why the guide makes you inspect retrieval (Step 7) before connecting an LLM (Step 8).

Why evaluation is hard
Answers are free text, so "correct" is fuzzy.
A failure could come from parsing, chunking, retrieval or generation, and you have to find which one.
Automated judges such as RAGAS usually use another LLM as the judge, which is imperfect itself.
You need a trustworthy question set (the golden dataset), and building one takes manual work and can be biased. 3. High-level architecture

                 ┌─────────── OFFLINE: INDEXING ───────────┐

Documents ──► Ingest/Parse ──► Chunk ──► Embed ──► Vector Store
(PDF/MD/HTML) (+metadata) (+metadata) (vectors) (vector+text+metadata)
│  
 ├──► BM25 index (Phase 2)
│
┌─────────── ONLINE: QUERYING ─────────┼──────────────┐
User question ──► Embed query ──► Vector search ─┐ │
└──► BM25 search (Phase 2) ─────────┼──► Hybrid fusion (P2)
│ │
└──► Rerank (P2)
│
Top chunks
│
Prompt = instructions + context + question
│
LLM
│
Answer + Citations

                 ┌─────────── QUALITY LOOP (Phase 3) ──────────┐

Golden dataset ──► Run pipeline ──► Retrieval metrics + Answer metrics
──► Report ──► CI pass/fail 4. The three phases
Phase Question it answers What we build

1. Working RAG (Steps 1–9) "Can it answer from my documents at all?" Domain, setup, ingestion, chunking, embeddings, vector DB, retrieval, generation, citations
2. Better retrieval (Steps 10–14) "Does it find the right evidence, and refuse when there isn't any?" BM25, hybrid fusion, cross-encoder reranking, grounded answers and refusals, versioned prompts
3. Evaluation + CI (Steps 15–19) "How do we know it improved, and stop it from getting worse?" Golden dataset, Recall@k and MRR, RAGAS, an evaluation script, CI thresholds
   The key idea is that Phase 1 gives us a baseline, Phase 2 tries to improve on it, and Phase 3 measures whether it actually did.

4. Recommended stack (what I found and why)
   I checked current sources. I'm Claude, made by Anthropic, so treat my view on which LLM to use with some skepticism. I'll give you the options fairly when we reach that step.

Layer Recommendation Main alternatives Why this one for this project
Language Python 3.11 or 3.12 none worth considering The RAG and ML ecosystem is Python-first
Orchestration No framework: plain Python. Maybe try LangChain later to compare. LangChain, LangGraph, LlamaIndex, Haystack Frameworks hide exactly the steps you need to explain in an interview, and they add an "abstraction tax" when debugging. You'll understand LangChain much better after building the pieces yourself. LangGraph is for multi-step agent workflows, which this project doesn't need.
Vector DB ChromaDB (current release 1.5.x, runs inside your Python process, saves to disk) Weaviate, Qdrant, pgvector, FAISS Chroma needs no server or Docker and stores vector, text and metadata together. Weaviate and Qdrant are more production-oriented but add infrastructure. FAISS is only a vector index, with no metadata storage. I'll explain all of these properly in Step 6.
Embeddings A local open-source model through sentence-transformers. Likely a small BGE model or Qwen3-Embedding-0.6B, decided in Step 5. OpenAI text-embedding-3-small, Voyage, Cohere, all-MiniLM-L6-v2 It's free, runs offline and needs no API key, and you can inspect the vectors directly. The strongest models on the MTEB benchmark are now LLM-based (such as Qwen3-Embedding), but the small ones run fine on a CPU.
Keyword search rank_bm25, or bm25s Elasticsearch/OpenSearch, Chroma's built-in sparse search rank_bm25 is small and easy to read, which makes it good for learning. bm25s is much faster (up to 500× in its authors' benchmark), which matters for large corpora. Our corpus will be small.
Reranker A local cross-encoder through sentence-transformers (for example BAAI/bge-reranker-v2-m3 or a small MS MARCO MiniLM) Cohere Rerank (managed API), Mixedbread, Jina, FlashRank, ColBERT Local means free and inspectable. Cohere is the easiest managed option and a good "what I'd do in production" comparison.
LLM Decide in Step 8. Any major API works, such as Claude, OpenAI or Gemini, or a local model through Ollama. none The deciding factors are cost, whether you already have an API key, and your hardware. Our code will keep the LLM call behind one function so the provider can be swapped.
PDF parsing Decide in Step 3: pypdf or PyMuPDF Unstructured, Docling, LlamaParse It depends on what your documents look like
Evaluation Retrieval metrics written by hand, plus RAGAS for generation DeepEval, TruLens, custom LLM judges Writing Recall@k and MRR yourself is roughly 20 lines and teaches you exactly what they mean. RAGAS is still the most widely used framework (docs.ragas.io recommends its newer "collections" API). We'll study its limitations.
Testing / CI pytest + GitHub Actions none Standard choices
Two things I need from you before we lock this in, since they affect the choices:

Your hardware: do you have a GPU, and how much RAM? CPU-only is fine, but it changes the model sizes.
An LLM API key: do you already have one? We don't need it until Step 8. 6. What you need to learn before coding
Most of this gets taught just in time, inside each step. Before Step 3, the only must-haves are:

LLM basics: tokens, context window, prompt, system/user messages, temperature, and why models hallucinate. This is a short lesson and comes first.
Python environment basics: virtual environments, pip, .env files and keeping API keys safe. This is covered in Step 2, and you probably know part of it already.
Everything else (embeddings, cosine similarity, vector DBs, BM25, rerankers, metrics) gets taught from first principles at the step where we use it.


---

# BUILD LOG: WHAT WE DID AND WHAT WE LEARNED

(Append to this after every step. This is the interview-prep record.)

## Step 1: Domain decision

**Chosen:** JPMorgan Chase 10-K annual reports from SEC EDGAR (starting with FY2025), HTML format. Other banks and years can be added later by editing `sources.yaml`.

**How we decided (reusable criteria for any RAG domain):**
- Enough documents and text for retrieval to be a real problem (not 3 PDFs).
- Exact-match terms (IDs, clause numbers, ratios), so BM25 has something to win at in Phase 2.
- Legally reusable and publishable. SEC filings are public.
- The LLM should NOT already know the documents. If it does, a good score can't tell retrieval from memory.
- You must be able to verify answers, because you hand-write the golden dataset.

**Rejected:** purchase orders from a contact. They are confidential (need the company's permission, not just a person's), and they are a poor fit for RAG: short, templated and similar, so embeddings can't tell them apart, and the natural questions ("total spend on vanilla in Q1") are aggregations that need SQL, not top-k retrieval. Interview point: *knowing when RAG is the wrong tool*.

**Key corrections to remember:**
- RAG does **not** train anything. Never say "we trained it on 10-Ks". Fine-tuning changes weights; RAG retrieves text at question time and the model is unchanged.
- Our bot is NOT "upload a file and chat". It answers over a pre-indexed library of documents; the user just asks.
- Generic questions ("what are the risks of banking?") are answerable from LLM memory, so they make a misleading golden dataset. Use specific, verifiable questions (exact figures, section content, cross-year comparisons) plus questions that should be refused.
- Planned control experiment: run the same questions on the LLM with no retrieval and compare. "Retrieval raised accuracy from X to Y" is the strongest interview line.
- Change one variable at a time when comparing (bank, file format, chunk size...), otherwise you can't attribute the effect.

**Finance terms picked up:** revenue; net income; net interest income (NII: interest earned on loans minus interest paid on deposits); CET1 ratio (high-quality capital relative to risky assets, a regulator-watched safety cushion); risk factors (Item 1A, plain-English list of things that could hurt the business); MD&A (management's own discussion of results).

## Step 2: Project setup

- **Virtual environment** (`python3 -m venv .venv`, `source .venv/bin/activate`): a private Python plus private libraries per project, so projects don't conflict. Alternatives: conda (heavier), uv (faster, newer).
- **requirements.txt**: the list of dependencies so another machine can run `pip install -r requirements.txt`. Add libraries only when a step needs them. Use `pip freeze | grep -iE "^(name1|name2)="` to keep only the libraries we chose, not their sub-dependencies.
- **.env** holds secrets (API keys) and is never committed. If a key is ever committed, deleting it in a later commit does NOT help (git history keeps it); you must **rotate** (revoke and replace) it.
- **.gitignore** is written BEFORE the first commit. Ours ignores `.venv/`, `.env`, `data/`, `chroma_db/`, `__pycache__/`, `*.pyc`.
- **Why `data/` is ignored differs from why `.env` is:** `.env` for security; `data/` because the files are large, regenerable by script and change independently of the code (hygiene, not secrecy). Interviewers like that you can tell the two reasons apart.
- **Gotcha we hit:** an empty `.gitignore` on disk (unsaved in the editor) ignores nothing. Always run `git status` to confirm `.env` and `.venv/` are NOT listed before committing.
- Reproducibility pattern: `sources.yaml` (committed, lists documents) + `scripts/download_data.py` (committed) + `data/` (ignored). Anyone who clones gets the same corpus with one command.

## Step 3: Ingestion (download + parse)

### 3A: Download (`scripts/download_data.py`)
- Reads `sources.yaml` (company, form, fiscal year, accession number, filename, URL) and saves each file to `data/raw/`.
- **SEC fair-access rules:** every request must send a `User-Agent` identifying you (name + contact email), and you must stay under 10 requests/second. We read it from the `SEC_USER_AGENT` environment variable so personal details never enter the repo.
- `requests.get(..., timeout=60)`: the timeout stops a stalled network hanging forever.
- `raise_for_status()`: turns HTTP errors (403/404/500) into exceptions. RAG-specific reason: otherwise an error page would be saved as if it were the filing, parsed, and indexed. Silent garbage in the index is the worst bug because retrieval still "works" but the evidence is wrong. Fail loudly at the earliest step.
- **Idempotent:** skips files that already exist (no wasted time, polite to SEC servers, safe to re-run).
- Learning-implementation limits: a production downloader would add retries with backoff, rate-limit pauses for many files, and checksums to detect changed filings.
- EDGAR URL anatomy: `/Archives/edgar/data/<CIK>/<accession-no-dashes>/<file>.htm`. CIK = permanent company ID; accession number = unique filing ID (a good source ID for citations).

### 3B: Parse HTML to text (`src/parse.py`)
- The filing is **inline XBRL (XHTML)**: 12.9M characters of HTML, only ~1.2M of which is real text. The rest is markup and a hidden `<ix:header>` metadata block (~223K characters of dates, URLs like `fasb.org/us-gaap/...`).
- We use BeautifulSoup + lxml. The `XMLParsedAsHTMLWarning` is harmless here (we want text, not XBRL structure), so we silence it with a comment.
- **Lessons from inspecting the output (never trust a parser blindly):**
  1. The hidden `ix:header` leaked junk into the text, and was removed with `.decompose()`.
  2. `get_text("\n")` puts every table cell on its own line: `Net interest income / 95,443 / 92,583 / 3`. Column headers end up far away, so a chunk can't tell which number is which year. Fix: render each table row as one line, cells joined by ` | `: `Net interest income | 95,443 | 92,583 | 3`.
  3. Remaining parser limits: `%` and `$` sit in their own cells (`17 | % | 18 | %`); table headers aren't repeated in later chunks; inline tags (bold/links) can split a sentence across lines.

### 3C: Sections
- 10-Ks follow a fixed legal structure: Item 1 Business, 1A Risk Factors, 1B Unresolved Staff Comments, 1C Cybersecurity, 2 Properties, 3 Legal Proceedings, 5 Market info, 7 MD&A, 7A Market Risk, 8 Financial Statements, 9A Controls, 10-14 governance, 15 Exhibits.
- **Why not split on the string "Risk Factors":** it appears 6 times (table-of-contents row, real heading, boilerplate, cross-references). Only one is the real heading. Use a **line-anchored regex** (`^Item (\d+[A-C]?)\.\s*(.*)$`) and skip lines containing ` | ` (the table of contents, which our table converter renders with pipes).
- **The surprise:** in JPM's filing, Items 7 and 8 are only *pointers* ("appears on pages 46-160"). The real MD&A and financial statements come after Item 15, in a page-numbered annual-report layout. A naive splitter labelled 85% of the document "Item 15 Exhibits", which is wrong and would make citations misleading. No unit test would catch this; only reading the output did. We fix it in chunking using page numbers.

## Step 4: Chunking (`src/chunk.py`)

### Concepts
- A **chunk** is the unit we embed, store, retrieve and cite. We chunk because (1) one vector for a whole document loses almost all detail, (2) prompts have limited space and cost per token, (3) retrieval needs units that are about one thing.
- **Trade-off:** too small = precise but answers get cut across chunks and lose context; too large = several topics blur into one vector, and the prompt fills with irrelevant text.
- **Overlap:** repeating the end of one chunk at the start of the next so a fact straddling a boundary is whole in at least one chunk. Zero overlap risks cutting facts in half; huge overlap (e.g. 400 of 500) wastes storage and returns near-duplicate chunks.
- **Tokens, not characters:** models and embedding models limit and bill by tokens (about 4 characters or 3/4 of a word each). Numbers and symbols cost more tokens than prose (`'3'`, `'%'`, `'.'` are separate tokens; `CET1` becomes `C`, `ET`, `1`), so tables hold fewer words per token.
- **tiktoken** with `cl100k_base` (OpenAI's tokenizer) is our counter. It is an *approximation*: the embedding model chosen in Step 5 has its own tokenizer and a maximum input length (often 512 tokens). Anything beyond the limit is silently truncated, so a 500-token chunk by our count could exceed a 512 limit by the model's count. Check this in Step 5, or choose a model with a long context.
- **Chunking strategies:** fixed-size windows (simple, cuts mid-sentence); recursive/boundary-aware (paragraphs, then sentences); semantic (split where topic changes, using embeddings; smarter but slower); structure-aware (use headings/sections). We use **structure-aware + sentence-aware**.

### What the code does (in order)
1. `parse_filing` produces text (tables flattened row by row).
2. `read_units` walks it line by line. Each line becomes a `Unit` (text, token count, section, page). Section = the latest real `Item N.` heading. **Page** comes from footers like `44 | JPMorgan Chase & Co./2025 Form 10-K`, `JPMorgan Chase & Co./2025 Form 10-K | 45`, or a bare number in Part I. A footer marks the END of a page, so lines are buffered until the footer reveals their page. Pages only count upward (a stray `238` can't be mistaken for a footer). Footers and running page headers ("Part I") are dropped as layout noise. Cover and table of contents get page 0 (unnumbered).
3. `relabel_annual_report` fixes the Item 15 problem: it reads the page ranges from the Item 7 and Item 8 pointer text with a regex (`pages 46-160`, `pages 162-314`) and relabels Item 15 units whose page falls in a range. So the MD&A is labelled Item 7 and financial statements Item 8, derived from the document itself, not hard-coded.
4. `split_unit` breaks long paragraphs into sentences (regex splits after `.!?` before a capital letter, so "U.S. dollar" isn't split). This lets overlap and boundaries fall *between sentences*. A sentence still over the limit is cut into raw token windows as a last resort.
5. `pack_section` runs per section (via `itertools.groupby`, which gives runs of consecutive units with the same section, so chunks stay in document order and **never cross a section boundary**). It fills a chunk greedily up to `max_tokens`; when the next unit won't fit, it emits the chunk and starts the next one with an `overlap_tail`: the last whole units fitting within `overlap` tokens.
6. `chunk_filing` joins units into text (`\n` between paragraphs/rows, a space between pieces of a split paragraph), and attaches flat scalar metadata: company, form, fiscal_year, accession, url, section, page_start, page_end, plus a `chunk_id` (`jpmorgan_10k_2025-00030`) and token_count. Metadata is flat because vector databases like Chroma only accept simple values.
7. `python -m src.chunk` writes everything to `data/chunks.jsonl` (one JSON object per line) and prints a report.

### Results on the JPM FY2025 filing (max 500, overlap 100)
- **740 chunks**; tokens per chunk: min 5, median 471, mean 456, max 498.
- Item 8 (financial statements) 349, Item 7 (MD&A) 237, Item 1A (risk factors) 53, Item 1 (business) 20, plus ~20 tiny sections.
- Verified by eye: overlap present (next chunk starts with the previous chunk's last sentence); pages match the printed filing (Item 1A chunk on p.11; MD&A starts p.46); table rows stay together.

### Known limitations (be honest about these in interviews)
- **10 stub chunks** under 40 tokens ("Item 1B ... None.", "Refer to Item 10."). They are real tiny sections, low value, harmless.
- Pages 43-45 (including the "Financial performance" table with CET1) are still labelled "Item 15", because Items 7/8 pointers start at page 46. **Page numbers are always right, so citations work; the section label is the weak part.**
- **Table headers are not repeated:** a chunk starting mid-table doesn't carry `2025 | 2024 | Change`. A production fix is to prepend the header row to every table chunk.
- Chunks don't carry a "contextual header" (e.g. `JPMorgan 10-K FY2025 > Item 1A`) in the text to be embedded. An experiment for later: prepend it and measure retrieval.
- 500/100 are **starting values, not truths.** They get tuned with Recall@k from the evaluation set (Phase 3).
- Tokenizer is an approximation of the embedding model's (see above).

### Testing introduced (`tests/test_chunk.py`, run with `python -m pytest`)
- Unit tests (fast, no network, tiny synthetic input): footer detection, page assignment, table-of-contents rows not treated as headings, Item 15 relabelling, chunk size limit, overlap present, and an end-to-end run on a tiny HTML file checking chunks never mix sections and metadata is complete.
- What a unit test can NOT catch: whether chunks are *good for retrieval*. That is judged later with the golden dataset (Phase 3). The Item 15 mislabel was found by reading output, not by a test.

### Interview Q&A for Steps 1-4
- *Why did you choose 10-Ks?* Recent, public, exact-match heavy, realistic messy tables, relevant to banks, LLM unlikely to have memorised the FY2025 filing.
- *Is this fine-tuning?* No. Fine-tuning changes the weights; RAG retrieves text at question time.
- *Why not feed the whole filing to the LLM?* Hundreds of pages: too large, slow and costly, and models find details buried in the middle worse. Retrieve the best few chunks instead.
- *Why chunk? What size, and why?* See concepts above; 500/100 are tunable starting values evaluated with Recall@k.
- *What does overlap prevent, and what does too much cost?* Facts cut at a boundary; too much wastes storage and returns near-duplicate chunks.
- *How do citations work?* Each chunk carries accession, section and page metadata from ingestion, so any retrieved chunk maps back to the filing and page.
- *What went wrong in parsing, and how did you find it?* Hidden XBRL junk, table cells split across lines, and 85% of the document mislabelled "Item 15". Found by inspecting output, not by trusting the parser.
- *Why does the SEC want a User-Agent, and where do you keep yours?* Fair-access policy; environment variable so personal details stay out of the repo.
- *What would you change at scale?* Parallel/robust downloads with retries, a layout-aware parser (tables, headers), header-repeating table chunks, and chunk parameters tuned per document type.


## Steps 5-14 summary (build-fast phase)

- **Embeddings (bge-small-en-v1.5):** 384 dimensions, 33M parameters, runs on CPU (820 chunks in ~3 min), 512-token limit. Normalised vectors so cosine = dot product. Queries use the model's retrieval prefix. We re-chunked at 450/90 tokens after measuring that 12/740 chunks exceeded 512 under the model's own tokenizer (silent truncation is a classic hidden RAG bug).
- **Chroma:** persistent local store, cosine space, one collection of chunk id + vector + text + flat metadata, rebuilt from `chunks.jsonl` each run so the index always matches the chunks.
- **Vector search findings:** good at topics ("cybersecurity risks" retrieved the right sections), weaker at specific figures ("CET1 ratio" ranked a table of regulatory minimums first; "net income" returned a segment's net income).
- **BM25 (rank-bm25):** keyword scoring from term frequency, inverse document frequency and length normalisation. Our tokenizer keeps numbers and codes whole. Wins on exact strings (`95,443`); loses when the question uses different words than the text.
- **Hybrid (RRF):** merge vector and BM25 rankings with `sum 1/(60+rank)`; rank-based so no score normalisation; duplicates merged by chunk id.
- **Reranking:** cross-encoder `ms-marco-MiniLM-L-6-v2` rescored the top 30 fused candidates. More precise per pair but costs one forward pass per candidate, so it only reorders a short list. It is trained on web passages, not financial tables, so its quality here must be measured, not assumed.
- **LLM layer:** one `generate()` function; Gemini free tier (key from AI Studio; free-tier content may be used by Google to improve products, which is fine for public SEC data but not for private documents) or local Ollama. Retries with exponential backoff on rate limits; temperature 0.
- **Grounded answers:** numbered passages, "use only these", mandatory `[n]` citations, one fixed refusal sentence, partial answers must say what is missing. The code keeps only sources the answer actually cited and drops citation numbers that were never provided. Refusal is detected by exact sentence match.
- **Prompts as files:** `prompts/answer_v1.txt`; a change becomes `answer_v2.txt` so evaluation results can be tied to a prompt version.
- **Testing approach:** LLM and retriever are injected into `answer_question`, so tests run with fakes (no key, no network). RRF math, tokenizer, citation filtering and refusal handling are unit tested; retrieval *quality* is for the golden dataset.
- **Open problems to address with measurements (M5):** wrong table ranked first for figure questions; table headers missing from chunks; no relevance threshold for "not in the filing" questions yet.

## Gemini setup findings (2026-11-20)
- Free key from aistudio.google.com works; the AI Studio rate-limit page did NOT list text models, so we found usable models by calling `client.models.list()` and sending a one-word request to each candidate.
- `gemini-2.5-flash` and `gemini-2.5-flash-lite` now return 404 (retired); `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` and `gemini-3.5-flash` work. `gemini-flash-latest` worked but took 157 s (rate-limit retries). Model names change often, so the model is an environment variable, never hard-coded in logic.
- Default: `gemini-3.5-flash-lite` (about 1.5 s per tiny call; light model is gentler on free-tier limits during evaluation).
- First real results: cybersecurity question answered with page-cited sources; "revenue in 2031" and "who won the 2022 world cup" both returned the fixed refusal sentence; "net interest income in 2025" returned $95.4 billion, matching the filing's $95,443 million, cited to p.47. Full run takes ~35 s including model loading, which is why a deployed app must load models once at startup.

## M5/M6 build log (2026-11-28)

### Retrieval experiments (golden set, 37 answerable questions) and what each taught
1. **Baseline** (450-token chunks, raw BM25 query): vector Hit@5 0.43 / BM25 0.46 / hybrid 0.51 / rerank 0.54. Weak.
2. **Diagnosis, not guessing:** for "net interest income in 2025" BM25 ranked the correct chunk 65th to 700th. Cause: the query contained "what", "was", "JPMorgan", "Chase", "in", which appear in nearly every chunk, so they drowned out the discriminative words. Fix: remove stopwords and the company name from the QUERY (not the index). BM25 Hit@5 0.46 to 0.68 with no re-indexing.
3. **Chunk size 450 to 250:** every non-reranker mode improved (BM25 0.68 to 0.73, vector 0.43 to 0.54, hybrid 0.57 to 0.68). Smaller chunks mean one table row is a larger share of the text, so it is less diluted. Cost: 820 to 1,463 chunks.
4. **Fusion weights** (vector:BM25 = 1:1, 1:2, 1:3, 1:5): MRR 0.50 / 0.54 / 0.54 / 0.55, Hit@10 0.78 / 0.81 / 0.81 / 0.78. Chose 1:3. Plateau, so no further tuning on 37 questions (it would overfit).
5. **Per question type (Hit@5):** section questions 0.90-1.00 for all modes; figure questions vector 0.41, BM25 0.59, hybrid 1:3 0.65; comparison questions vector 0.25, BM25 0.88, hybrid 0.50. Vector search is weak on numbers; equal-weight fusion dilutes BM25's strength on comparisons.
6. **Reranker (ms-marco-MiniLM-L-6-v2) hurt:** MRR 0.39 vs 0.50 for hybrid, and 1.8 s/query on CPU. It is trained on web-search passages, not financial tables. Kept in the code, off by default. A bigger reranker (bge-reranker-base) could not be tested: the download stalled at 0% CPU for 12 minutes (diagnosed from the process list, not guessed) and was killed.
7. **Decision:** default mode is weighted hybrid. BM25 alone is nominally better at the top ranks (Hit@5 0.73 vs 0.68) but with 37 questions that is a two-question difference; hybrid has the best Hit@10 (0.81) and should generalise better to paraphrased questions. Honest framing for interviews: "I measured, and the reranker didn't help on tables; here is why I think so and what I'd try next."

### Things that went wrong (good interview stories)
- The eval script was killed once with exit 137 and I assumed out-of-memory. Re-running with memory monitoring showed a 1.4 GB peak, so the assumption was wrong; the cause was never identified. Lesson: measure before explaining.
- Code defaults (450/90) silently differed from the index actually built (250/50). Found while writing the Dockerfile, which rebuilds from code defaults. Fixed by making the measured values the defaults.
- Gemini model names rot: `gemini-2.5-flash` and `-flash-lite` started returning 404. Found by listing models for the key and test-calling candidates.
- The golden-dataset validator initially printed "verified by a human: 44/44" after Claude (not a human) checked the answers. Changed it to report who verified.

### Evaluation design
- `eval/golden.jsonl`: 44 questions; a chunk is relevant if it contains any evidence string, so relevance survives re-chunking.
- `eval/run_retrieval.py`: Hit@k (any relevant chunk in the top k; used instead of Recall@k because several chunks can be relevant), MRR, median latency.
- `eval/run_answers.py`: full pipeline plus an LLM judge returning correct/faithful. Also reports retrieval-found-the-evidence separately, so a wrong answer can be traced to retrieval or to generation. Refusal behaviour is checked without a judge. Judge caveats: same model family as the generator, small sample.
- `eval/gate.py` + `eval/thresholds.json`: CI fails if retrieval Hit@5/Hit@10/MRR falls below the thresholds (baseline minus a tolerance). Verified to fail (exit 1) when a threshold is set impossibly high. Retrieval-only on purpose: deterministic and needs no API key.

### M6: serving
- FastAPI: models load once at startup (lifespan), `/ask`, `/health`, static single-page UI. UI renders the answer as text nodes (never as HTML), so model output can't inject markup.
- Errors: LLM failure to 503 with a generic message (internals not leaked), validation to 422, unexpected to 500 with a generic message and a logged traceback.
- Rate limiting: per-IP 6/minute plus a global 300/day cap, in-memory sliding window. Limitation: per-process; Redis for multiple instances.
- CI: tests job, then eval-gate job that rebuilds corpus and index from scratch.
- Dockerfile bakes the index into the image (fast start, no volume). Not built here because Docker isn't installed in this environment.

### Answer-level evaluation results (2026-11-28, k=6, judge gemini-3.5-flash-lite)
- 31/37 answerable correct (0.84); 25/25 correct whenever the evidence was retrieved; retrieval found the evidence for 26/37 (0.70); faithful 31/31; cited 31/31; wrongly refused 6/37; by type: section 10/10, partial 2/2, figure 14/17, comparison 5/8. Median latency 1.0 s.
- **All failures are retrieval failures.** The system declines instead of guessing, which is the desired failure mode for a financial assistant. Wrong refusals: q012-q014 (segment net income), q032 (dividends per share), q034 (which segment earned most): evidence not retrieved; q035 (shares outstanding): evidence retrieved but the table row had lost its year header, so the model declined.
- **Bug found by the evaluation:** the Bitcoin question's reply was "<refusal sentence> [1][2][3][4][5][6]". Detection used `startswith(REFUSAL)` including the final period, so it was counted as an answer with 6 sources. Fix: `is_refusal()` strips citations and trailing punctuation before comparing; the answer is normalised to the canonical sentence and sources are cleared. Regression test added. After the fix 7/7 refusal questions refuse. Interview point: prompts ("reply with exactly this sentence and nothing else") are requests, not guarantees; validate the output in code.
- **Next improvement with the best expected payoff:** make each table chunk self-describing (repeat the table's header row and a short title line). It targets both the retrieval misses on figures/comparisons and the q035-style year ambiguity. Measure with `eval/run_retrieval.py` and `eval/run_answers.py` before and after.
