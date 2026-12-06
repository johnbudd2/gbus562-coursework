"""Ridgeway Restaurant Supply order reader.

Sends one customer email to Claude with the order-desk system prompt, the
catalog, and the standing orders, then prints the JSON reply, the input and
output tokens, and how long the call took.

Usage:
    python week-07/orders.py --from orders@blueherondiner.example \
        --email "Just send our usual order. Thanks!" [--model claude-sonnet-5]
"""

import argparse
import json
import sys
import time
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
DATA = HERE / "ridgeway"
REPO = HERE.parent
# The key lives in the folder above the repository, never inside it.
KEY_FILES = [REPO.parent / "API-Key.txt", REPO.parent / "course_API.txt"]


def load_api_key() -> str:
    """Read the API key at runtime. It is only held in memory, never written."""
    for path in KEY_FILES:
        if path.is_file():
            key = path.read_text(encoding="utf-8").strip()
            if key:
                return key
    names = " or ".join(str(p) for p in KEY_FILES)
    sys.exit(f"No API key found. Put it in {names}.")


def build_system_prompt() -> str:
    """order-prompt.txt, then catalog.csv, then standing-orders.csv."""
    prompt = (DATA / "order-prompt.txt").read_text(encoding="utf-8").strip()
    catalog = (DATA / "catalog.csv").read_text(encoding="utf-8").strip()
    standing = (DATA / "standing-orders.csv").read_text(encoding="utf-8").strip()
    return (
        f"{prompt}\n\n"
        f"## Catalog (catalog.csv)\n{catalog}\n\n"
        f"## Standing orders (standing-orders.csv)\n{standing}\n"
    )


def parse_reply(text: str):
    """Return the reply as a Python object, or None if it isn't valid JSON."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else ""
        cleaned = cleaned.rsplit("```", 1)[0]
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def make_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=load_api_key())


def read_order(client: anthropic.Anthropic, sender: str, email: str, model: str) -> dict:
    """Send one email to Claude. API errors are raised to the caller.

    Returns the message sent (input), the raw reply text (output), the parsed
    reply (reply, None if not valid JSON), stop_reason, tokens, and seconds.
    """
    user_message = f"From: {sender}\n\n{email}"
    start = time.perf_counter()
    response = client.messages.create(
        model=model,
        max_tokens=16000,
        system=build_system_prompt(),
        messages=[{"role": "user", "content": user_message}],
    )
    seconds = time.perf_counter() - start
    text = "".join(block.text for block in response.content if block.type == "text")
    return {
        "input": user_message,
        "output": text,
        "reply": parse_reply(text),
        "stop_reason": response.stop_reason,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "seconds": seconds,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Read one emailed order with Claude.")
    parser.add_argument("--from", dest="sender", required=True,
                        help="the customer's email address")
    parser.add_argument("--email", required=True, help="the text of the customer's email")
    parser.add_argument("--model", default="claude-sonnet-5",
                        help="Claude model ID (default: claude-sonnet-5)")
    args = parser.parse_args()

    try:
        result = read_order(make_client(), args.sender, args.email, args.model)
    except anthropic.NotFoundError as e:
        sys.exit(f"Model not found ({args.model}): {e.message}")
    except anthropic.RateLimitError as e:
        sys.exit(f"Rate limited, try again shortly: {e.message}")
    except anthropic.APIStatusError as e:
        sys.exit(f"API error {e.status_code}: {e.message}")
    except anthropic.APIConnectionError as e:
        sys.exit(f"Could not reach the API: {e}")

    if result["stop_reason"] == "refusal":
        print("Claude declined this request.", file=sys.stderr)
    elif result["stop_reason"] == "max_tokens":
        print("Warning: the reply was cut off at max_tokens.", file=sys.stderr)

    if result["reply"] is None:
        print("Warning: the reply was not valid JSON. Raw reply:", file=sys.stderr)
        print(result["output"])
    else:
        print(json.dumps(result["reply"], indent=2))

    print()
    print(f"Input tokens:  {result['input_tokens']}")
    print(f"Output tokens: {result['output_tokens']}")
    print(f"Seconds:       {result['seconds']:.2f}")


if __name__ == "__main__":
    main()
