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
