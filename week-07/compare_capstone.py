"""Week 7: compare Claude models on the capstone CDI query tool.

Runs every case in week-06/test-cases.csv through the capstone (capstone/cdi_query.py's
review()) on each model named with --models, with prompt caching off, and decides PASS
or FAIL with the Week 6 evaluation's check() function.

For every case on every model it appends one JSON line to week-07/runs/compare.jsonl:
timestamp, model, case_id, input, output, input_tokens, output_tokens, seconds, result.
Tokens and seconds are totals across every Claude call made for that case (seconds is
time spent in the calls themselves). This program is the only thing that writes that log.

Usage (from the repository folder):
    python week-07/compare_capstone.py --models claude-sonnet-5 claude-opus-5-5
    python week-07/compare_capstone.py --models claude-opus-5-5 --cases T1 T5
The API key is read by cdi_query from the folder above the repository; this script
never touches it.
"""

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "week-06"))

from evaluate_capstone import CASES_FILE, check  # noqa: E402  (also puts capstone/ on the path)
from cdi_query import review  # noqa: E402

PRICES = HERE / "prices.csv"
LOG = HERE / "runs" / "compare.jsonl"


def load_prices() -> dict:
    with PRICES.open(newline="", encoding="utf-8") as f:
        return {r["model"]: (float(r["input_per_million"]), float(r["output_per_million"]))
                for r in csv.DictReader(f)}


def log(entry: dict) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def run_case(case: dict, model: str) -> dict:
    path = REPO / case["request"]
    chart = path.read_text(encoding="utf-8")
    stats: dict = {}
    output = ""
    try:
        output = review(path, model, stats, cache=False)
        reasons = check(case, output, chart)
    except Exception as e:  # API error, refusal, cut-off reply: the case fails
        output = output or f"ERROR: {type(e).__name__}: {e}"
        reasons = [f"tool error: {type(e).__name__}: {e}"]
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": model,
        "case_id": case["id"],
        "input": chart,
        "output": output,
        "input_tokens": stats.get("input_tokens", 0),
        "output_tokens": stats.get("output_tokens", 0),
        "seconds": round(stats.get("api_seconds", 0.0), 2),
        "result": "FAIL" if reasons else "PASS",
    }
    log(entry)
    return {**entry, "reasons": reasons, "calls": stats.get("calls", 0)}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Compare Claude models on the capstone test cases")
    p.add_argument("--models", nargs="+", required=True, help="model IDs, as listed in prices.csv")
    p.add_argument("--cases", nargs="+", help="only these case IDs (default: all)")
    args = p.parse_args()

    prices = load_prices()
    missing = [m for m in args.models if m not in prices]
    if missing:
        sys.exit(f"No price in {PRICES.name} for: {', '.join(missing)}")
    with CASES_FILE.open(encoding="utf-8", newline="") as f:
        cases = [c for c in csv.DictReader(f) if not args.cases or c["id"] in args.cases]
    if not cases:
        sys.exit("No matching cases.")

    summary = []
    for model in args.models:
        print(f"\n=== {model} ===", flush=True)
        results = []
        for case in cases:
            print(f"running {case['id']} ...", file=sys.stderr, flush=True)
            r = run_case(case, model)
            results.append(r)
            print(f"{case['id']}  {r['result']}"
                  + (f"  {'; '.join(r['reasons'])}" if r["reasons"] else ""), flush=True)
        n = len(results)
        in_p, out_p = prices[model]
        cost = sum(r["input_tokens"] * in_p + r["output_tokens"] * out_p for r in results) / 1e6
        summary.append((
            model,
            f"{sum(r['result'] == 'PASS' for r in results)}/{n}",
            f"{sum(r['input_tokens'] for r in results) / n:,.0f}",
            f"{sum(r['output_tokens'] for r in results) / n:,.0f}",
            f"${cost / n:.4f}",
            f"{sum(r['seconds'] for r in results) / n:.1f}",
        ))

    headers = ("Model", "Passed", "Avg input tok", "Avg output tok", "Avg cost/case", "Avg seconds")
    widths = [max(len(h), *(len(row[i]) for row in summary)) for i, h in enumerate(headers)]
    print()
    print("  ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for row in summary:
        print("  ".join(v.ljust(w) for v, w in zip(row, widths)))
    print(f"\nLogged to {LOG.relative_to(REPO)}")


if __name__ == "__main__":
    main()
