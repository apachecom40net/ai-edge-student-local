"""
MAKE 0 -- ONE LOGGED CALL

The smallest possible complete thing: one call, measured, logged, validated.

This is MAKE 1 in miniature -- and here we DO give you the measurement code,
exactly once, so you can see the shape of it before you write your own.
Read it closely. In MAKE 1 you write these lines yourself, and that is the point.

    python hello_call.py       # ~$0.0001
"""

import os
import time
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from aiedge import LogWriter, dotenv_path, here, price_of, validate_make

# .env lives in the REPO ROOT; this script lives in make0_the_gate/. A bare
# load_dotenv() only searches the CURRENT DIRECTORY, so it would miss it.
# dotenv_path(__file__) finds the repo root no matter where you ran this from.
load_dotenv(dotenv_path(__file__), override=True)

if not os.environ.get("ANTHROPIC_API_KEY"):
    raise SystemExit(
        "\nNo ANTHROPIC_API_KEY.\n\n"
        "Create a file called .env in the REPO ROOT (next to pyproject.toml):\n\n"
        "    ANTHROPIC_API_KEY=sk-ant-...\n\n"
        "Not in this directory -- the repo root. And check that .gitignore\n"
        "excludes it before you ever commit.\n"
    )

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

MODEL = "claude-haiku-4-5-20251001"
# Anchor the log to THIS directory, not to wherever your shell happens to be.
log = LogWriter(assignment="a0", path=here(__file__) / "log.jsonl")

# --- the fifteen lines. In MAKE 1, these are yours to write. ----------------
t0 = time.perf_counter()
resp = client.messages.create(
    model=MODEL,
    max_tokens=256,
    messages=[{"role": "user", "content": "In one sentence: what is an LLM agent?"}],
)
elapsed = time.perf_counter() - t0

in_tok = resp.usage.input_tokens      # the API TELLS you. Never count words.
out_tok = resp.usage.output_tokens
text = resp.content[0].text           # content is a LIST of blocks, not a string

log.write(
    model=MODEL,
    input_tokens=in_tok,
    output_tokens=out_tok,
    latency_s=elapsed,
    cost_usd=price_of(MODEL, in_tok, out_tok),
    correctness="unk",
    extra={},
    output_preview=text,
)
# --- end -------------------------------------------------------------------

print(f"\n{text}\n")
print(f"  in={in_tok}  out={out_tok}  {elapsed:.2f}s  "
      f"${price_of(MODEL, in_tok, out_tok):.6f}")

log.summary()
validate_make(0, path=here(__file__) / "log.jsonl")
print("Gate passed. Commit log.jsonl and go to MAKE 1.\n")
