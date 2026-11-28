"""Compare retrieval modes on the golden dataset.

A retrieved chunk counts as relevant if its text contains any of the question's evidence strings.
Metrics (refusal questions are skipped; they have nothing to retrieve):
  Hit@k   share of questions with at least one relevant chunk in the top k (what "Recall@k" means when one hit is enough)
  MRR     mean of 1/rank of the first relevant chunk (0 if none in the top 10)
Run: python eval/run_retrieval.py [vector bm25 hybrid rerank]   (default: all modes)
"""
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.search import MODES, search  # noqa: E402

KS = (1, 3, 5, 10)


def first_relevant_rank(hits, evidence):
    for rank, hit in enumerate(hits, 1):
        if any(e in hit["text"] for e in evidence):
            return rank
    return None


def evaluate(questions, mode):
    ranks, latencies = [], []
    for q in questions:
        start = time.perf_counter()
        hits = search(q["question"], k=max(KS), mode=mode)
        latencies.append(time.perf_counter() - start)
        ranks.append(first_relevant_rank(hits, q["evidence"]))
    result = {f"hit@{k}": sum(1 for r in ranks if r and r <= k) / len(ranks) for k in KS}
    result["mrr"] = sum(1 / r for r in ranks if r) / len(ranks)
    result["latency_ms"] = statistics.median(latencies) * 1000
    return result, ranks


def main():
    modes = sys.argv[1:] or list(MODES)
    questions = [json.loads(line) for line in open(ROOT / "eval" / "golden.jsonl", encoding="utf-8")]
    questions = [q for q in questions if not q["refuse"]]
    search(questions[0]["question"], k=1, mode="rerank")  # warm up models so latency excludes loading
    print(f"{len(questions)} answerable questions\n")
    print(f"{'mode':<8}" + "".join(f"{'hit@' + str(k):>8}" for k in KS) + f"{'MRR':>8}{'ms/query':>10}")
    per_mode = {}
    for mode in modes:
        result, ranks = evaluate(questions, mode)
        per_mode[mode] = ranks
        print(f"{mode:<8}" + "".join(f"{result[f'hit@{k}']:>8.2f}" for k in KS) + f"{result['mrr']:>8.2f}{result['latency_ms']:>10.0f}")
    print("\nQuestions where the best mode still misses the top 5:")
    for i, q in enumerate(questions):
        if all(per_mode[m][i] is None or per_mode[m][i] > 5 for m in modes):
            print(f"  {q['id']} [{q['type']}] {q['question'][:80]}")


if __name__ == "__main__":
    main()
