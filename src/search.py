import argparse

from src.bm25 import bm25_search
from src.rerank import rerank
from src.retrieve import vector_search

BM25_WEIGHT = 3.0  # on this corpus (figures, table rows) keyword matches are more reliable than embeddings; see eval/run_retrieval.py
RRF_K = 60  # standard constant from the original reciprocal rank fusion paper; dampens the weight of top ranks
MODES = ("vector", "bm25", "hybrid", "rerank")


def reciprocal_rank_fusion(rankings, k=5, rrf_k=RRF_K, weights=None):
    """Merge several ranked lists of chunks into one.

    Each chunk scores sum(1 / (rrf_k + rank)) over the lists it appears in (rank starts at 1), so a chunk that
    ranks well in several lists wins. Only ranks are used, so BM25 and cosine scores (different scales) need no
    normalisation. Duplicates are merged by chunk_id. `weights` (one per list, default all 1) lets a more
    trustworthy list count for more.
    """
    scores, by_id = {}, {}
    weights = weights or [1.0] * len(rankings)
    for ranking, weight in zip(rankings, weights):
        for rank, chunk in enumerate(ranking, 1):
            scores[chunk["chunk_id"]] = scores.get(chunk["chunk_id"], 0.0) + weight / (rrf_k + rank)
            by_id.setdefault(chunk["chunk_id"], chunk)
    best = sorted(scores, key=scores.get, reverse=True)[:k]
    return [{**by_id[cid], "score": scores[cid]} for cid in best]


def search(query, k=5, mode="hybrid", candidates=30):
    """Retrieve k chunks for a query.

    Modes:
        vector: embedding similarity only.
        bm25:   keyword match only.
        hybrid: vector + BM25 merged with weighted reciprocal rank fusion (the default).
        rerank: hybrid top `candidates`, then reordered by a cross-encoder. Slowest; on our golden set the small
                MS MARCO reranker made results WORSE, so it is not the default.
    """
    if mode == "vector":
        return vector_search(query, k)
    if mode == "bm25":
        return bm25_search(query, k)
    if mode not in ("hybrid", "rerank"):
        raise ValueError(f"unknown mode '{mode}' (choose from {MODES})")
    fused = reciprocal_rank_fusion(
        [vector_search(query, candidates), bm25_search(query, candidates)],
        k=candidates if mode == "rerank" else k,
        weights=[1.0, BM25_WEIGHT],
    )
    return rerank(query, fused, k) if mode == "rerank" else fused


def main():
    parser = argparse.ArgumentParser(description="Compare retrieval modes")
    parser.add_argument("query")
    parser.add_argument("-k", type=int, default=3)
    parser.add_argument("--mode", choices=MODES, help="one mode; default shows all")
    args = parser.parse_args()
    for mode in [args.mode] if args.mode else MODES:
        print(f"\n===== {mode} =====")
        for rank, hit in enumerate(search(args.query, args.k, mode), 1):
            m = hit["metadata"]
            print(f"#{rank} {hit['score']:.3f} p.{m['page_start']} {m['section'][:28]:<28} {hit['text'][:110]!r}")


if __name__ == "__main__":
    main()
