from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

from src.config import EMBED_MODEL, QUERY_PREFIX

# bge-small's context window. fastembed (ONNX runtime) replaced sentence-transformers so the service fits in ~300 MB
# of RAM instead of ~600 MB (no PyTorch). The vectors are identical to the PyTorch model's (cosine similarity 1.0).
MAX_SEQ_LENGTH = 512


@lru_cache(maxsize=1)
def get_model():
    """Load the embedding model once per process (loading takes a second or two)."""
    return TextEmbedding(EMBED_MODEL)


def _normalise(vectors):
    vectors = np.asarray(list(vectors), dtype=np.float32)
    return (vectors / np.linalg.norm(vectors, axis=1, keepdims=True)).tolist()


def embed_documents(texts, batch_size=32):
    """Embed passages. Returns one unit-length vector (list of floats) per text.

    Vectors are normalised, so cosine similarity equals the dot product.
    """
    return _normalise(get_model().embed(texts, batch_size=batch_size))


def embed_query(text):
    """Embed a user question (with the model's query prefix). Returns one unit-length vector."""
    return _normalise(get_model().embed([QUERY_PREFIX + text]))[0]


def token_lengths(texts):
    """Token count of each text under the embedding model's own tokenizer (what the 512 limit applies to)."""
    tokenizer = get_model().model.tokenizer
    return [len(enc.ids) for enc in tokenizer.encode_batch(list(texts))]
