import os
from functools import lru_cache

# Small cross-encoder trained for passage ranking (22M parameters, CPU friendly, 512-token limit).
RERANK_MODEL = os.environ.get("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")


@lru_cache(maxsize=1)
def get_reranker():
    # Optional feature: needs `pip install sentence-transformers` (not in requirements.txt, to keep the service small).
    from sentence_transformers import CrossEncoder

    return CrossEncoder(RERANK_MODEL, max_length=512)


def rerank(query, chunks, k=5):
    """Re-score candidate chunks by reading the query and each chunk together, and keep the best k.

    A bi-encoder (our embedding model) embeds query and chunk separately; a cross-encoder sees both at once,
    so it is more precise but must run once per candidate, which is why it only reorders a short list.
    """
    if not chunks:
        return []
    scores = get_reranker().predict([(query, c["text"]) for c in chunks])
    ranked = sorted(zip(chunks, scores), key=lambda pair: pair[1], reverse=True)[:k]
    return [{**chunk, "score": float(score)} for chunk, score in ranked]
