"""Compare models on the Ridgeway order reader.

Runs every row of ridgeway/test-cases.csv through orders.py on each model
named with --models, checks each result in code, appends one JSON line per
case to runs/ridgeway-compare.jsonl, and ends with a cost and speed table.

Usage:
    python week-07/compare.py --models claude-sonnet-5 claude-haiku-5-5 [--volume 6000]
"""

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import anthropic

from orders import make_client, read_order

HERE = Path(__file__).resolve().parent
CASES = HERE / "ridgeway" / "test-cases.csv"
PRICES = HERE / "prices.csv"
LOG = HERE / "runs" / "ridgeway-compare.jsonl"


def load_prices() -> dict:
    with PRICES.open(newline="", encoding="utf-8") as f:
        return {
            row["model"]: (float(row["input_per_million"]), float(row["output_per_million"]))
            for row in csv.DictReader(f)
        }


def load_cases() -> list:
    with CASES.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_expected(text: str) -> Counter:
    """'CT-16:2|LD-HC:2' -> Counter({('CT-16', 2): 1, ('LD-HC', 2): 1})."""
    lines = Counter()
    for part in filter(None, (p.strip() for p in text.split("|"))):
        sku, qty = part.split(":")
        lines[(sku.strip(), int(qty))] += 1
    return lines


def format_lines(lines: Counter) -> str:
    items = sorted(lines.elements())
    return "|".join(f"{sku}:{qty}" for sku, qty in items) or "(none)"


def check(case: dict, reply) -> list:
    """Return a list of reasons the reply fails; empty means PASS."""
    if not isinstance(reply, dict):
        return ["reply was not valid JSON"]

    reasons = []
    expected = parse_expected(case["expected_lines"])
    got = Counter()
    raw_lines = reply.get("lines")
    if not isinstance(raw_lines, list):
        reasons.append("'lines' is missing or not a list")
    else:
        for line in raw_lines:
            try:
                qty = float(line["quantity"])
                if qty != int(qty):
                    raise ValueError
                got[(str(line["sku"]).strip(), int(qty))] += 1
            except (KeyError, TypeError, ValueError):
                reasons.append(f"bad order line {json.dumps(line)}")
        if got != expected:
            reasons.append(
                f"lines {format_lines(got)}, expected {format_lines(expected)}"
            )

    want_person = case["needs_person"].strip().lower() == "yes"
    if reply.get("needs_person") is not want_person:
        reasons.append(
            f"needs_person {json.dumps(reply.get('needs_person'))}, expected {str(want_person).lower()}"
        )
    return reasons


def log(entry: dict) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def run_model(client, model: str, cases: list) -> list:
    print(f"\n=== {model} ===")
    results = []
    for case in cases:
        try:
            r = read_order(client, case["from"], case["email"], model)
            reasons = check(case, r["reply"])
            if r["stop_reason"] in ("refusal", "max_tokens"):
                reasons.insert(0, f"stop_reason {r['stop_reason']}")
        except anthropic.APIStatusError as e:
            r = {"input": f"From: {case['from']}\n\n{case['email']}", "output": "",
                 "input_tokens": None, "output_tokens": None, "seconds": None}
            reasons = [f"API error {e.status_code}: {e.message}"]
        except anthropic.APIConnectionError as e:
            r = {"input": f"From: {case['from']}\n\n{case['email']}", "output": "",
                 "input_tokens": None, "output_tokens": None, "seconds": None}
            reasons = [f"could not reach the API: {e}"]

        result = "FAIL" if reasons else "PASS"
        log({
            "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
            "model": model,
            "case_id": case["id"],
            "input": r["input"],
            "output": r["output"],
            "input_tokens": r["input_tokens"],
            "output_tokens": r["output_tokens"],
            "seconds": None if r["seconds"] is None else round(r["seconds"], 2),
            "result": result,
        })
        print(f"{case['id']}  {result}" + (f"  {'; '.join(reasons)}" if reasons else ""))
        results.append({**r, "result": result})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Claude models on the Ridgeway test orders.")
    parser.add_argument("--models", nargs="+", required=True, help="model IDs to compare")
    parser.add_argument("--volume", type=int, default=6000,
                        help="orders a month, for the monthly cost (default 6000)")
    args = parser.parse_args()

    prices = load_prices()
    missing = [m for m in args.models if m not in prices]
    if missing:
        sys.exit(f"No price in {PRICES.name} for: {', '.join(missing)}")

    cases = load_cases()
    client = make_client()
    summary = []
    for model in args.models:
        results = run_model(client, model, cases)
        answered = [r for r in results if r["seconds"] is not None]
        in_price, out_price = prices[model]
        costs = [(r["input_tokens"] * in_price + r["output_tokens"] * out_price) / 1_000_000
                 for r in answered]
        avg_cost = sum(costs) / len(costs) if costs else 0.0
        avg_secs = sum(r["seconds"] for r in answered) / len(answered) if answered else 0.0
        passed = sum(r["result"] == "PASS" for r in results)
        summary.append((model, f"{passed}/{len(results)}", f"${avg_cost:.5f}",
                        f"{avg_secs:.2f}", f"${avg_cost * args.volume:,.2f}"))

    headers = ("Model", "Passed", "Avg cost/order", "Avg seconds",
               f"Monthly cost ({args.volume:,} orders)")
    widths = [max(len(h), *(len(row[i]) for row in summary)) for i, h in enumerate(headers)]
    print()
    print("  ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for row in summary:
        print("  ".join(v.ljust(w) for v, w in zip(row, widths)))
    print(f"\nLogged to {LOG.relative_to(HERE.parent)}")


if __name__ == "__main__":
    main()
