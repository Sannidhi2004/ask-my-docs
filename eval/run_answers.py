"""Evaluate full answers (retrieval + generation) on the golden dataset with an LLM judge.

For every question: run the pipeline, then ask the judge LLM whether the answer is CORRECT (matches the reference)
and FAITHFUL (every claim is supported by the retrieved passages). Refusal behaviour is checked without a judge.

Caveats: the judge is an LLM (here the same model family as the generator), so it can be lenient or wrong;
treat the numbers as a regression signal, not ground truth. Free-tier rate limits make this slow (--delay).
Run: python eval/run_answers.py [--k 6] [--delay 5] [--limit N]
"""
import argparse
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.answer import answer_question  # noqa: E402
from src.llm import generate  # noqa: E402

JUDGE_SYSTEM = (
    "You are a strict evaluator of a question-answering system over SEC filings. "
    "Reply with a single JSON object and nothing else."
)
JUDGE_TEMPLATE = """Question: {question}

Reference answer (verified against the filing): {expected}

System answer: {answer}

Passages the system was shown:
{context}

Return JSON: {{"correct": true or false, "faithful": true or false, "note": "one short sentence"}}
- correct: the system answer states the key facts of the reference answer. Numbers must match. Extra correct detail is fine. If the reference says some part is not in the filing, the system answer must say so too. A refusal is NOT correct for an answerable question.
- faithful: every factual claim in the system answer is supported by the passages above (ignore the reference when judging this)."""


def judge(question, expected, result):
    context = "\n\n".join(f"[{i}] {c['text'][:1500]}" for i, c in enumerate(result["retrieved"], 1))
    prompt = JUDGE_TEMPLATE.format(question=question, expected=expected, answer=result["answer"], context=context)
    raw = generate(JUDGE_SYSTEM, prompt, temperature=0.0, max_tokens=300)
    match = re.search(r"\{.*\}", raw, re.S)
    try:
        return json.loads(match.group(0))
    except (AttributeError, json.JSONDecodeError):
        return {"correct": None, "faithful": None, "note": f"unparseable judge reply: {raw[:80]}"}


def rate(values):
    values = [v for v in values if v is not None]
    return f"{sum(values)}/{len(values)} = {sum(values) / len(values):.2f}" if values else "n/a"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=6)
    parser.add_argument("--delay", type=float, default=5.0, help="seconds between questions (free-tier rate limits)")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--type", help="only questions of this type, e.g. refusal")
    args = parser.parse_args()

    questions = [json.loads(line) for line in open(ROOT / "eval" / "golden.jsonl", encoding="utf-8")]
    questions = [q for q in questions if not args.type or q["type"] == args.type]
    questions = questions[: args.limit] if args.limit else questions
    rows = []
    for n, q in enumerate(questions, 1):
        start = time.perf_counter()
        result = answer_question(q["question"], k=args.k)
        latency = time.perf_counter() - start
        retrieved_ok = any(e in c["text"] for c in result["retrieved"] for e in q["evidence"]) if q["evidence"] else None
        verdict = {"correct": None, "faithful": None, "note": ""}
        if not q["refuse"] and not result["refused"]:
            time.sleep(args.delay)
            verdict = judge(q["question"], q["expected_answer"], result)
        rows.append(
            {
                "id": q["id"], "type": q["type"], "question": q["question"], "answer": result["answer"],
                "refused": result["refused"], "n_sources": len(result["sources"]), "retrieved_relevant": retrieved_ok,
                "latency_s": round(latency, 1), **verdict,
            }
        )
        print(f"[{n}/{len(questions)}] {q['id']} {q['type']:<10} refused={result['refused']!s:<5} "
              f"correct={verdict['correct']} faithful={verdict['faithful']} retrieved_relevant={retrieved_ok}", flush=True)
        time.sleep(args.delay)

    answerable = [r for r in rows if r["type"] != "refusal"]
    refusals = [r for r in rows if r["type"] == "refusal"]
    answered = [r for r in answerable if not r["refused"]]
    print("\n==== SUMMARY ====")
    print(f"answerable questions:               {len(answerable)}")
    print(f"  correct:                          {rate([r['correct'] if not r['refused'] else False for r in answerable])}")
    print(f"  correct, when evidence retrieved: {rate([r['correct'] for r in answerable if r['retrieved_relevant'] and not r['refused']])}")
    print(f"  retrieval found the evidence:     {rate([bool(r['retrieved_relevant']) for r in answerable])}")
    print(f"  faithful (of answered):           {rate([r['faithful'] for r in answered])}")
    print(f"  has citations (of answered):      {rate([r['n_sources'] > 0 for r in answered])}")
    print(f"  wrongly refused:                  {rate([r['refused'] for r in answerable])}")
    print(f"unanswerable questions correctly refused: {rate([r['refused'] for r in refusals])}")
    by_type = defaultdict(list)
    for r in answerable:
        by_type[r["type"]].append(r["correct"] if not r["refused"] else False)
    print("correct by type:", {t: rate(v) for t, v in by_type.items()})
    latencies = sorted(r["latency_s"] for r in rows)
    print(f"latency (retrieval + generation): median {latencies[len(latencies) // 2]}s, max {latencies[-1]}s")

    out = ROOT / "eval" / "results" / f"answers_{time.strftime('%Y%m%d_%H%M%S')}.json"
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"details: {out}")


if __name__ == "__main__":
    main()
