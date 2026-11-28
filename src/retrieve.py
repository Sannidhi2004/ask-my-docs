import argparse

from src.embed import embed_query
from src.index import get_collection


def vector_search(query, k=5):
    """Return the k chunks whose embeddings are closest to the query.

    Returns:
        List of {"chunk_id", "text", "metadata", "score"}, best first. score is cosine similarity (1 = identical direction).
    """
    result = get_collection().query(query_embeddings=[embed_query(query)], n_results=k)
    return [
        {"chunk_id": cid, "text": text, "metadata": meta, "score": 1 - dist}
        for cid, text, meta, dist in zip(
            result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]


def main():
    parser = argparse.ArgumentParser(description="Vector search over the indexed filings")
    parser.add_argument("query")
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    for rank, hit in enumerate(vector_search(args.query, args.k), 1):
        m = hit["metadata"]
        print(f"\n#{rank}  score {hit['score']:.3f}  {m['section'][:50]}  p.{m['page_start']}-{m['page_end']}  [{hit['chunk_id']}]")
        print(hit["text"][:400].replace("\n", " "))


if __name__ == "__main__":
    main()
