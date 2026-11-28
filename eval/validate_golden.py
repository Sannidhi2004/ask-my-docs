"""Check the golden dataset against the indexed filing: every evidence string must appear in at least one chunk.

Run: python eval/validate_golden.py   (exit code 1 if any question is broken)
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
chunks = [json.loads(line) for line in open(ROOT / "data" / "chunks.jsonl", encoding="utf-8")]
questions = [json.loads(line) for line in open(ROOT / "eval" / "golden.jsonl", encoding="utf-8")]

problems = 0
for q in questions:
    if q["refuse"]:
        continue
    if not q["evidence"]:
        print(f"{q['id']} has no evidence strings"); problems += 1; continue
    pages = sorted({c["metadata"]["page_start"] for c in chunks for e in q["evidence"] if e in c["text"]})
    if not pages:
        print(f"{q['id']} evidence not found in any chunk: {q['evidence']}"); problems += 1
    elif "--pages" in sys.argv:
        print(f"{q['id']} pages {pages[:6]}  {q['question'][:70]}")

print(f"\n{len(questions)} questions: {dict(Counter(q['type'] for q in questions))}")
human = sum(q["verified"] and q.get("verified_by", "").startswith("human") for q in questions)
checked = sum(q["verified"] for q in questions)
print(f"{'OK' if not problems else str(problems) + ' problem(s)'}; checked: {checked}/{len(questions)} (of which by a human: {human})")
sys.exit(1 if problems else 0)
