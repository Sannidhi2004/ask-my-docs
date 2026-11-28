"""Quality gate for CI: exit 1 if retrieval quality on the golden set drops below eval/thresholds.json.

Needs the indexed corpus (download, chunk, index). Uses retrieval metrics only, so it needs no LLM key and is deterministic.
Run: python eval/gate.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from run_retrieval import evaluate  # noqa: E402


def main():
    thresholds = json.loads((ROOT / "eval" / "thresholds.json").read_text())
    questions = [json.loads(line) for line in open(ROOT / "eval" / "golden.jsonl", encoding="utf-8")]
    questions = [q for q in questions if not q["refuse"]]
    result, _ = evaluate(questions, thresholds["mode"])
    failed = False
    print(f"mode={thresholds['mode']}  questions={len(questions)}")
    for metric in ("hit@5", "hit@10", "mrr"):
        ok = result[metric] >= thresholds[metric]
        failed |= not ok
        print(f"  {metric:<7} {result[metric]:.2f}  (minimum {thresholds[metric]:.2f})  {'ok' if ok else 'REGRESSION'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
