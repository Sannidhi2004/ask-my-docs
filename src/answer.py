import argparse
import re

from src.config import ROOT
from src.llm import generate
from src.search import search

PROMPT_VERSION = "answer_v1"
REFUSAL = "The provided filings do not contain enough information to answer this question."
CITATION = re.compile(r"\[(\d+)\]")


def is_refusal(answer):
    """True if the model declined. Tolerates citations or punctuation after the sentence ("...question [1][2].")."""
    cleaned = CITATION.sub("", answer).strip().lower()
    return cleaned.startswith(REFUSAL.rstrip(".").lower())


def load_system_prompt(version=PROMPT_VERSION):
    return (ROOT / "prompts" / f"{version}.txt").read_text(encoding="utf-8").format(refusal=REFUSAL)


def format_context(chunks):
    """Number each chunk and label it with where it came from, so the model can cite [n] and a reader can verify."""
    parts = []
    for i, chunk in enumerate(chunks, 1):
        m = chunk["metadata"]
        label = f"{m['company']} {m['form']} FY{m['fiscal_year']}, {m['section']} (p. {m['page_start']})"
        parts.append(f"[{i}] {label}\n{chunk['text']}")
    return "\n\n".join(parts)


def format_source(number, chunk):
    m = chunk["metadata"]
    pages = m["page_start"] if m["page_start"] == m["page_end"] else f"{m['page_start']}-{m['page_end']}"
    return {
        "number": number,
        "chunk_id": chunk["chunk_id"],
        "label": f"{m['company']} {m['form']} FY{m['fiscal_year']}, {m['section'].rstrip('.')}, p. {pages}",
        "url": m["url"],
    }


def answer_question(question, retriever=search, llm=generate, k=5):
    """Retrieve context, ask the LLM to answer from it, and attach the sources it actually cited.

    Args:
        question: the user's question.
        retriever: function (query, k) -> chunks. Swapped for hybrid search later; a fake in tests.
        llm: function (system, user) -> text. A fake in tests.

    Returns:
        {"question", "answer", "refused": bool, "sources": [...cited only...], "retrieved": [...all chunks...]}
        "cited" means the answer contains [n]. Citations pointing at a number that was never given are dropped.
        A citation shows which passage the model relied on; it does not prove the claim is correct.
    """
    chunks = retriever(question, k)
    user_message = f"Context passages:\n\n{format_context(chunks)}\n\nQuestion: {question}"
    answer = llm(load_system_prompt(), user_message)

    refused = is_refusal(answer)
    if refused:
        answer = REFUSAL  # drop any citations the model attached to its refusal
    cited = sorted({int(n) for n in CITATION.findall(answer) if 1 <= int(n) <= len(chunks)})
    sources = [] if refused else [format_source(n, chunks[n - 1]) for n in cited]
    return {"question": question, "answer": answer, "refused": refused, "sources": sources, "retrieved": chunks}


def main():
    parser = argparse.ArgumentParser(description="Ask a question about the indexed filings")
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    result = answer_question(args.question, k=args.k)
    print(f"\n{result['answer']}\n")
    if result["sources"]:
        print("Sources:")
        for s in result["sources"]:
            print(f"  [{s['number']}] {s['label']}")
    elif not result["refused"]:
        print("(warning: the answer cites no sources)")


if __name__ == "__main__":
    main()
