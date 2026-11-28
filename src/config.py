from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CHUNKS_PATH = ROOT / "data" / "chunks.jsonl"
CHROMA_PATH = ROOT / "chroma_db"
COLLECTION = "filings"

# 384-dimensional, 33M parameters (runs on CPU), 512-token input limit.
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
# bge models are trained to match a short question to a long passage when the question carries this prefix.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
