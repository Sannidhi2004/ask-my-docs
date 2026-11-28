from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.config import EMBED_MODEL, QUERY_PREFIX


@lru_cache(maxsize=1)
def get_model():
    """Load the embedding model once per process (loading takes a few seconds)."""
    return SentenceTransformer(EMBED_MODEL)


def embed_documents(texts, batch_size=32):
    """Embed passages. Returns one unit-length vector (list of floats) per text.

    Vectors are normalised, so cosine similarity equals the dot product.
    """
    vectors = get_model().encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=len(texts) > 100)
    return vectors.tolist()


def embed_query(text):
    """Embed a user question (with the model's query prefix). Returns one unit-length vector."""
    return get_model().encode(QUERY_PREFIX + text, normalize_embeddings=True).tolist()


def token_lengths(texts):
    """Token count of each text under the embedding model's own tokenizer (what the 512 limit applies to)."""
    tokenizer = get_model().tokenizer
    return [len(ids) for ids in tokenizer(texts, add_special_tokens=True)["input_ids"]]
