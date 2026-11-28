import argparse
import json
import re
import statistics
from collections import Counter
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

import tiktoken
import yaml

from src.parse import ITEM_HEADING, parse_filing

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CHUNKS_PATH = ROOT / "data" / "chunks.jsonl"

# Chosen by measurement: on the golden set 250/50 beat 450/90 for every retrieval mode (see notes.md). Also well under
# the embedding model's 512-token limit even though bge counts ~5-10% more tokens than cl100k.
MAX_TOKENS = 250
OVERLAP = 50

# cl100k_base is OpenAI's tokenizer: an approximation until the embedding model is chosen (Step 5).
ENCODING = tiktoken.get_encoding("cl100k_base")

# Page footers: "44 | JPMorgan Chase & Co./2025 Form 10-K", "JPMorgan Chase & Co./2025 Form 10-K | 45",
# or (in Part I of the filing) a bare page number on its own line.
FOOTER_LEFT = re.compile(r"^(\d{1,3}) \| .*Form 10-K$")
FOOTER_RIGHT = re.compile(r"^.*Form 10-K \| (\d{1,3})$")
BARE_NUMBER = re.compile(r"^\d{1,3}$")
RUNNING_HEADER = re.compile(r"^Part (?:I|II|III|IV)$")
PAGES_POINTER = re.compile(r"pages (\d+)\s*[–-]\s*(\d+)")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z“\"(])")


@dataclass
class Unit:
    """One line of parsed text (a paragraph, heading or table row) plus where it came from."""

    text: str
    tokens: int
    section: str
    page: int = 0  # 0 = unnumbered (cover page, front matter)
    continues: bool = False  # True if this piece continues the previous one (a split paragraph)


def count_tokens(text):
    return len(ENCODING.encode(text))


def make_unit(text, section, page=0, continues=False):
    # +1 budgets for the newline that joins this unit to the previous one.
    return Unit(text, count_tokens(text) + 1, section, page, continues)


def footer_page(line, last_page):
    """Return the page number if `line` is a page footer, else None.

    Pages only count upwards, which stops a stray number in the text being mistaken for a footer.
    """
    match = FOOTER_LEFT.match(line) or FOOTER_RIGHT.match(line)
    if match:
        page = int(match.group(1))
        return page if page > last_page else None
    if BARE_NUMBER.match(line) and int(line) == last_page + 1:
        return int(line)
    return None


def read_units(text):
    """Walk the parsed text line by line, tagging each line with its section and page.

    A footer marks the END of a page, so lines are buffered until the footer reveals their page number.
    Footers and running page headers are dropped: they are layout noise, not content.
    """
    units, page_buffer = [], []
    section, last_page = "Front matter", 0
    for line in text.split("\n"):
        page = footer_page(line, last_page)
        if page is not None:
            for unit in page_buffer:
                unit.page = page
            page_buffer, last_page = [], page
            continue
        if RUNNING_HEADER.match(line):
            continue
        if ITEM_HEADING.match(line) and " | " not in line:
            section = line.strip()
        unit = make_unit(line, section)
        units.append(unit)
        page_buffer.append(unit)
    for unit in units:
        if unit.section == "Front matter":
            unit.page = 0  # cover and table of contents have no printed page number
    return units


def relabel_annual_report(units):
    """Give the MD&A and financial statements their real section names.

    In this filing Items 7 and 8 only point at page ranges ("appears on pages 46-160") and the real content
    comes after Item 15. We read those ranges from the pointer text and relabel Item 15 units that fall in them.
    """
    labels, ranges = {}, {}
    for unit in units:
        heading = ITEM_HEADING.match(unit.section)
        item = heading.group(1) if heading else None
        if item in ("7", "8") and item not in ranges:
            pointer = PAGES_POINTER.search(unit.text)
            if pointer:
                ranges[item] = (int(pointer.group(1)), int(pointer.group(2)))
                labels[item] = unit.section
    for unit in units:
        if unit.section.startswith("Item 15"):
            for item, (first, last) in ranges.items():
                if first <= unit.page <= last:
                    unit.section = labels[item]
    return units


def split_unit(unit, limit, max_tokens):
    """Break a long paragraph into sentence-sized units so chunk boundaries and overlap can fall between sentences.

    A sentence that is still longer than max_tokens is cut into raw token windows as a last resort.
    """
    if unit.tokens <= limit:
        return [unit]
    pieces = []
    for sentence in SENTENCE_END.split(unit.text):
        ids = ENCODING.encode(sentence)
        if len(ids) < max_tokens:
            pieces.append(sentence)
        else:
            step = max_tokens - 1
            pieces.extend(ENCODING.decode(ids[i : i + step]) for i in range(0, len(ids), step))
    return [
        make_unit(piece, unit.section, unit.page, continues=(i > 0))
        for i, piece in enumerate(pieces)
    ]


def overlap_tail(units, overlap):
    """Return the last whole units whose total size fits in `overlap` tokens."""
    tail, total = [], 0
    for unit in reversed(units):
        if total + unit.tokens > overlap:
            break
        tail.insert(0, unit)
        total += unit.tokens
    return tail


def join_units(units):
    text = ""
    for i, unit in enumerate(units):
        text += unit.text if i == 0 else (" " if unit.continues else "\n") + unit.text
    return text


def pack_section(units, max_tokens, overlap):
    """Greedily fill chunks of up to max_tokens from one section's units; each chunk starts with the previous chunk's tail."""
    groups, current = [], []
    for unit in units:
        if current and sum(u.tokens for u in current) + unit.tokens > max_tokens:
            groups.append(current)
            current = overlap_tail(current, overlap)
            while current and sum(u.tokens for u in current) + unit.tokens > max_tokens:
                current.pop(0)
        current.append(unit)
    if current:
        groups.append(current)
    return groups


def chunk_filing(path, source, max_tokens=MAX_TOKENS, overlap=OVERLAP):
    """Parse one filing and return its chunks.

    Args:
        path: raw .htm file.
        source: its entry from sources.yaml (company, form, fiscal_year, accession, url, file).
        max_tokens: upper bound on chunk size (approximate: cl100k_base tokens).
        overlap: tokens repeated from the end of one chunk at the start of the next.

    Returns:
        List of {"chunk_id", "text", "token_count", "metadata"}. Chunks never cross a section boundary.
        Metadata values are flat scalars so they can be stored in a vector database.
    """
    units = relabel_annual_report(read_units(parse_filing(path)))
    units = [piece for unit in units for piece in split_unit(unit, overlap, max_tokens)]

    stem = Path(source["file"]).stem
    chunks = []
    # groupby yields runs of consecutive units with the same section, so chunks stay in document order.
    for section, run in groupby(units, key=lambda u: u.section):
        for group in pack_section(list(run), max_tokens, overlap):
            text = join_units(group)
            if not text.strip():
                continue
            pages = [u.page for u in group]
            chunks.append(
                {
                    "chunk_id": f"{stem}-{len(chunks):05d}",
                    "text": text,
                    "token_count": count_tokens(text),
                    "metadata": {
                        "company": source["company"],
                        "form": source["form"],
                        "fiscal_year": source["fiscal_year"],
                        "accession": source["accession"],
                        "url": source["url"],
                        "section": section,
                        "page_start": min(pages),
                        "page_end": max(pages),
                    },
                }
            )
    return chunks


def print_report(chunks):
    sizes = [c["token_count"] for c in chunks]
    print(f"chunks: {len(chunks):,}")
    print(f"tokens/chunk: min {min(sizes)}, median {int(statistics.median(sizes))}, "
          f"mean {int(statistics.mean(sizes))}, max {max(sizes)}")
    print("chunks per section:")
    for section, count in Counter(c["metadata"]["section"] for c in chunks).most_common():
        print(f"  {count:>5}  {section[:80]}")


def main():
    parser = argparse.ArgumentParser(description="Chunk the filings listed in sources.yaml into data/chunks.jsonl")
    parser.add_argument("--max-tokens", type=int, default=MAX_TOKENS)
    parser.add_argument("--overlap", type=int, default=OVERLAP)
    args = parser.parse_args()

    sources = yaml.safe_load((ROOT / "sources.yaml").read_text())
    chunks = []
    for source in sources:
        chunks.extend(chunk_filing(RAW_DIR / source["file"], source, args.max_tokens, args.overlap))

    with CHUNKS_PATH.open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    print_report(chunks)
    print(f"wrote {CHUNKS_PATH}")


if __name__ == "__main__":
    main()
