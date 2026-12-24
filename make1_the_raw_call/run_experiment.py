"""
MAKE 1 -- THE RAW CALL

No framework. No agent. No tools. One function, called twenty-four times, with
one thing changed each time. This is the floor of everything that follows.

The experiment matrix:

    2 models   x  2 system prompts  x  3 temperatures  x  2 padding conditions
    = 24 calls

Run it:

    python run_experiment.py

...and it will immediately fail, because measure() is not written. That is the
assignment. Scroll down.
"""

import os
import time

from anthropic import Anthropic
from dotenv import load_dotenv

from aiedge import LogWriter, dotenv_path, here, price_of, validate_make

# .env lives in the REPO ROOT; this script lives in make1_the_raw_call/.
# A bare load_dotenv() searches only the CURRENT DIRECTORY -- so it would miss it
# if you ran this from the repo root (which VS Code likes to do).
load_dotenv(dotenv_path(__file__), override=True)

if not os.environ.get("ANTHROPIC_API_KEY"):
    raise SystemExit(
        "\nNo ANTHROPIC_API_KEY. Put it in .env in the REPO ROOT:\n\n"
        "    ANTHROPIC_API_KEY=sk-ant-...\n"
    )

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

ASSIGNMENT = "a1"

# Anchor the log to THIS directory, not to wherever your shell happens to be.
# `python run_experiment.py` and `python make1_the_raw_call/run_experiment.py`
# must write to the same place. They do not, unless you do this.
LOG_PATH = here(__file__) / "log.jsonl"

# ---------------------------------------------------------------------------
# THE MATRIX
# ---------------------------------------------------------------------------

# CHANGED FOR MAKE 1: temperature is only accepted by these two models in this
# experiment. Claude 4.7+ models reject it (HTTP 400 in API version 2026-10-21),
# so they are kept below as reference and are NOT used by the matrix.
MODELS = {
    "haiku": "claude-haiku-4-5-20251001",  # temperature OK
    "sonnet": "claude-sonnet-4-6",  # temperature OK
    # "opus": "claude-opus-5-6",  # CHANGED FOR MAKE 1: rejects temperature, not used
    # "sonnet5": "claude-sonnet-5-6",  # CHANGED FOR MAKE 1: rejects temperature, not used
    # "haiku5": "claude-haiku-5-5",  # CHANGED FOR MAKE 1: rejects temperature, not used
}

SYSTEM_PROMPTS = {
    "terse": "You are a terse assistant. Answer in one sentence. No preamble.",
    "verbose": (
        "You are a thorough and thoughtful assistant. Explain your reasoning "
        "carefully, consider alternative interpretations, and provide context "
        "so the reader fully understands the answer."
    ),
}

TEMPERATURES = [0.0, 0.7, 1.0]

USER_PROMPT = "Why is the sky blue?"

# The padding. This is not filler -- it is the whole point of one of your charts.
# It is irrelevant text prepended to the system prompt. The answer will not
# change. The bill will.
PADDING = (
    "Reference material (may or may not be relevant):\n"
    + ("The quick brown fox jumps over the lazy dog. " * 260)
    + "\n\n"
)


# ---------------------------------------------------------------------------
# YOUR JOB -- this is the assignment
# ---------------------------------------------------------------------------


def measure(model: str, system: str, temperature: float, user_prompt: str) -> dict:
    """Make ONE call. Time it. Read what it cost. Return the facts.

    This is about fifteen lines. Those fifteen lines are the measurement reflex
    that every later MAKE depends on. We are not going to write them for you.

    Steps:

      1. Record the wall-clock time before the call.
             t0 = time.perf_counter()

      2. Make the call:
             resp = client.messages.create(
                 model=model,
                 system=system,
                 temperature=temperature,
                 max_tokens=1024,
                 messages=[{"role": "user", "content": user_prompt}],
             )

      3. Record the time after. The difference is your latency.
             elapsed = time.perf_counter() - t0

      4. Pull the token counts off the response. They live here:
             resp.usage.input_tokens
             resp.usage.output_tokens
         Do NOT estimate tokens by counting words. The API tells you the truth.
         Print `resp.usage` once and look at it with your own eyes.

      5. Pull the text out. The response content is a LIST of blocks:
             text = resp.content[0].text

      6. Compute the cost. We gave you this one:
             cost = price_of(model, resp.usage.input_tokens, resp.usage.output_tokens)

      7. Return a dict with these exact keys:
             input_tokens, output_tokens, latency_s, cost_usd, text

    Wrap the call in try/except. One 429 should not kill a 24-call run -- but if
    a call fails, the failure is data too. Decide what you want to do about it,
    and say so in your FINDINGS.
    """

    # CHANGED FOR MAKE 1: temperature is passed so the matrix really varies it.
    # Works with anthropic<1.0 (pinned in pyproject.toml) on haiku-4-5 and sonnet-4-6.
    # The newer SDK (2.x) does not accept the `temperature` keyword at all.
    t0 = time.perf_counter()

    resp = client.messages.create(
        model=model,
        system=system,
        temperature=temperature,
        max_tokens=1024,
        messages=[{"role": "user", "content": user_prompt}],
    )

    elapsed = time.perf_counter() - t0

    resp.usage.input_tokens
    resp.usage.output_tokens

    text = resp.content[0].text

    cost = price_of(model, resp.usage.input_tokens, resp.usage.output_tokens)

    return {
        "input_tokens": resp.usage.input_tokens,
        "output_tokens": resp.usage.output_tokens,
        "latency_s": elapsed,
        "cost_usd": cost,
        "text": text,
    }

    # raise NotImplementedError(
    #     "measure() is the assignment. Read the docstring above and write it. "
    #     "About fifteen lines."
    # )


# ---------------------------------------------------------------------------
# THE HARNESS -- this part we wrote. Read it; you will imitate it later.
# ---------------------------------------------------------------------------


def main() -> None:
    log = LogWriter(assignment=ASSIGNMENT, path=LOG_PATH)
    total = len(MODELS) * len(SYSTEM_PROMPTS) * len(TEMPERATURES) * 2
    i = 0

    for tier, model in MODELS.items():
        for sys_id, system in SYSTEM_PROMPTS.items():
            for temp in TEMPERATURES:
                for padded in (False, True):
                    i += 1
                    full_system = (PADDING + system) if padded else system

                    print(
                        f"[{i:2d}/{total}] {tier:6s} {sys_id:7s} t={temp} padded={padded!s:5s} ...",
                        end=" ",
                        flush=True,
                    )

                    m = measure(model, full_system, temp, USER_PROMPT)

                    # Padding tokens = however many tokens the padding added.
                    # You know the unpadded input size from the unpadded run --
                    # but the honest way is to ask the API. Think about it, then
                    # decide, then defend the decision in FINDINGS.
                    pad_tokens = m["input_tokens"] if padded else 0

                    log.write(
                        model=model,
                        input_tokens=m["input_tokens"],
                        output_tokens=m["output_tokens"],
                        latency_s=m["latency_s"],
                        cost_usd=m["cost_usd"],
                        params={"temperature": temp, "max_tokens": 1024},
                        correctness="unk",  # MAKE 1 is the last time this is legal
                        extra={
                            "temperature": float(temp),
                            "sys_id": sys_id,
                            "model_tier": tier,
                            "context_padding_tokens": int(pad_tokens),
                        },
                        output_preview=m["text"],
                    )
                    print(f"{m['latency_s']:.2f}s  ${m['cost_usd']:.5f}")

                    time.sleep(0.3)  # be kind to the rate limiter

    log.summary()
    validate_make(1, path=LOG_PATH)


if __name__ == "__main__":
    main()
