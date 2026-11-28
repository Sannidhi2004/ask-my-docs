import json

import chromadb
from chromadb.config import Settings

from src.config import CHROMA_PATH, CHUNKS_PATH, COLLECTION
from src.embed import embed_documents, get_model, token_lengths


def get_collection(create=False):
    client = chromadb.PersistentClient(path=str(CHROMA_PATH), settings=Settings(anonymized_telemetry=False))
    if create:
        # Rebuild from scratch so the index always matches data/chunks.jsonl exactly.
        if COLLECTION in [c.name for c in client.list_collections()]:
            client.delete_collection(COLLECTION)
        return client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
    return client.get_collection(COLLECTION)


def load_chunks(path=CHUNKS_PATH):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def build_index():
    """Embed every chunk in data/chunks.jsonl and store vector + text + metadata in Chroma."""
    chunks = load_chunks()
    texts = [c["text"] for c in chunks]

    limit = get_model().max_seq_length
    too_long = sum(1 for n in token_lengths(texts) if n > limit)
    if too_long:
        print(f"WARNING: {too_long}/{len(chunks)} chunks exceed the model's {limit}-token limit and will be truncated")

    vectors = embed_documents(texts)
    collection = get_collection(create=True)
    batch = 500
    for i in range(0, len(chunks), batch):
        part = chunks[i : i + batch]
        collection.add(
            ids=[c["chunk_id"] for c in part],
            embeddings=vectors[i : i + batch],
            documents=[c["text"] for c in part],
            metadatas=[c["metadata"] for c in part],
        )
    print(f"indexed {collection.count()} chunks ({len(vectors[0])} dimensions) into {CHROMA_PATH}")


if __name__ == "__main__":
    build_index()
