import re
from functools import lru_cache

from rank_bm25 import BM25Okapi

from src.index import load_chunks

# Keeps numbers whole ("95,443", "14.6") and terms like "cet1", which matter a lot in financial text.
TOKEN = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*")


# Words that match almost every chunk (question words, function words, the company name) and drown out the
# terms that identify the right passage. Removed from the QUERY only; chunk text is indexed unchanged.
STOPWORDS = frozenset(
    "a an and are as at be by did do does for from has have how in is it its of on or s than that the their "
    "to was were what when where which who why will with jpmorgan chase jpmorganchase".split()
)


def tokenize(text):
    return TOKEN.findall(text.lower())


def query_terms(query):
    return [t for t in tokenize(query) if t not in STOPWORDS]


@lru_cache(maxsize=1)
def _index():
    chunks = load_chunks()
    return chunks, BM25Okapi([tokenize(c["text"]) for c in chunks])


def bm25_search(query, k=5):
    """Return the k chunks with the highest BM25 keyword score for the query.

    Returns:
        List of {"chunk_id", "text", "metadata", "score"}, best first. Chunks sharing no term with the query are omitted.
    """
    chunks, bm25 = _index()
    scores = bm25.get_scores(query_terms(query))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k]
    return [{**chunks[i], "score": float(scores[i])} for i in best if scores[i] > 0]
