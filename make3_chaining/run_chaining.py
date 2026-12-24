"""
MAKE 3 -- CHAINING

Wire the output of one call into the input of the next, by hand. No framework.
Each chain is a list of prompt templates. Step N's output text is substituted
into step N+1's prompt as {prev}. That substitution IS the chain.

The experiment:

    3 chain lengths  x  5 repetitions  = 30 calls   (1 + 2 + 3 calls per rep)

    chain_len=1  answer directly
    chain_len=2  list facts -> answer from the facts
    chain_len=3  list facts -> answer from the facts -> rewrite for a child

Correctness (mechanical, so it is reproducible):
    final step:        "pass" if the answer mentions KEYWORD, else "fail"
    intermediate step: "pass" if it returned any text, else "fail"

Run it (costs a few cents):

    python make3_chaining/run_chaining.py

Note: LogWriter APPENDS. Running this twice puts 60 rows in log.jsonl, and
validate_make counts them all. Delete log.jsonl first if you want a clean run.

Then check your work (free, no API call):

    python check_make.py 3
"""

import os
import statistics
import time

import matplotlib

matplotlib.use("Agg")  # write to a file; no display needed
import matplotlib.pyplot as plt
from anthropic import Anthropic
from dotenv import load_dotenv

from aiedge import LogWriter, dotenv_path, here, validate_make

# .env lives in the REPO ROOT; this script lives in make3_chaining/.
load_dotenv(dotenv_path(__file__), override=True)

if not os.environ.get("ANTHROPIC_API_KEY"):
    raise SystemExit(
        "\nNo ANTHROPIC_API_KEY. Put it in .env in the REPO ROOT:\n\n"
        "    ANTHROPIC_API_KEY=sk-ant-...\n"
    )

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

ASSIGNMENT = "a3"
HERE = here(__file__)
LOG_PATH = HERE / "log.jsonl"
CHART_PATH = HERE / "make3_chart.png"

MODEL = "claude-haiku-4-5-20251001"  # the cheap one; chaining is about wiring, not IQ
TEMPERATURE = 0.7  # MAKE 1 showed temperature changes output; keep it fixed here
REPS = 5
MAX_TOKENS = 512

QUESTION = "Why is the sky blue?"
KEYWORD = "scatter"  # the final answer must mention this to count as "pass"

# ---------------------------------------------------------------------------
# THE CHAINS -- each step's {prev} is the previous step's output text.
# ---------------------------------------------------------------------------

CHAINS: dict[int, list[str]] = {
    1: [
        "Answer in two sentences: {q}",
    ],
    2: [
        "List the 3 scientific facts needed to answer this question, as short bullets.\n"
        "Question: {q}",
        "Using ONLY the facts below, answer the question in two sentences.\n"
        "Question: {q}\n\nFacts:\n{prev}",
    ],
    3: [
        "List the 3 scientific facts needed to answer this question, as short bullets.\n"
        "Question: {q}",
        "Using ONLY the facts below, answer the question in two sentences.\n"
        "Question: {q}\n\nFacts:\n{prev}",
        "Rewrite the answer below for a curious 10-year-old, in two sentences. "
        "Keep it accurate.\n\n{prev}",
    ],
}


# ---------------------------------------------------------------------------
# ONE CHAIN, ONE CALL AT A TIME
# ---------------------------------------------------------------------------


def run_chain(chain_len: int, rep: int, log: LogWriter) -> list[dict]:
    """Run one chain end to end. Log every step. Return the rows for this run."""
    steps = CHAINS[chain_len]
    prev = ""
    rows = []

    for i, template in enumerate(steps):
        prompt = template.format(q=QUESTION, prev=prev)
        is_final = i == len(steps) - 1

        t0 = time.perf_counter()
        try:
            resp = client.messages.create(
                model=MODEL,
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "user", "content": prompt}],
            )
        except Exception as e:  # a failed call is data too: log it, stop this chain
            entry = log.write(
                model=MODEL,
                input_tokens=0,
                output_tokens=0,
                latency_s=time.perf_counter() - t0,
                cost_usd=0.0,
                correctness="fail",
                params={"temperature": TEMPERATURE, "max_tokens": MAX_TOKENS},
                extra={"chain_len": chain_len, "step": i + 1, "rep": rep},
                error=str(e)[:500],
            )
            rows.append(entry)
            break

        elapsed = time.perf_counter() - t0
        text = resp.content[0].text
        prev = text

        if is_final:
            verdict = "pass" if KEYWORD in text.lower() else "fail"
        else:
            verdict = "pass" if text.strip() else "fail"

        entry = log.write(
            model=MODEL,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
            latency_s=elapsed,
            correctness=verdict,
            params={"temperature": TEMPERATURE, "max_tokens": MAX_TOKENS},
            extra={"chain_len": chain_len, "step": i + 1, "rep": rep},
            output_preview=text,
        )
        rows.append(entry)

    return rows


# ---------------------------------------------------------------------------
# THE RUN
# ---------------------------------------------------------------------------


def main() -> None:
    log = LogWriter(assignment=ASSIGNMENT, path=LOG_PATH)
    all_rows = []

    total = sum(len(CHAINS[n]) for n in CHAINS) * REPS
    done = 0
    for rep in range(1, REPS + 1):
        for chain_len in CHAINS:
            rows = run_chain(chain_len, rep, log)
            all_rows.extend(rows)
            done += len(rows)
            final = rows[-1]
            print(
                f"rep {rep}/{REPS}  chain_len={chain_len}  "
                f"{len(rows)} call(s)  final={final.correctness}  "
                f"${sum(r.cost_usd for r in rows):.5f}"
            )
            time.sleep(0.3)  # be kind to the rate limiter

    print(f"\n{done} calls logged (of about {total} planned).")
    make_chart(all_rows)
    validate_make(3, path=LOG_PATH)


# ---------------------------------------------------------------------------
# THE CHART -- the title states what was measured, from this run's numbers.
# ---------------------------------------------------------------------------


def make_chart(rows: list) -> None:
    lengths = sorted(CHAINS)
    cost_by_len = {}
    pass_by_len = {}
    for n in lengths:
        mine = [r for r in rows if r.extra["chain_len"] == n]
        # cost of one whole chain: sum the steps of each rep, then average over reps
        per_rep = {}
        for r in mine:
            per_rep.setdefault(r.extra["rep"], 0.0)
            per_rep[r.extra["rep"]] += r.cost_usd
        cost_by_len[n] = statistics.mean(per_rep.values()) if per_rep else 0.0
        finals = [r for r in mine if r.extra["step"] == n]
        pass_by_len[n] = (
            sum(r.correctness == "pass" for r in finals) / len(finals) if finals else 0.0
        )

    base = cost_by_len[1] or 1e-12
    ratio3 = cost_by_len[3] / base

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(
        [str(n) for n in lengths],
        [cost_by_len[n] for n in lengths],
        color="#4C72B0",
    )
    for bar, n in zip(bars, lengths, strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{pass_by_len[n]:.0%} pass",
            ha="center",
            va="bottom",
        )
    ax.set_xlabel("calls in the chain")
    ax.set_ylabel("mean cost per chain (USD)")
    ax.set_title(f"A 3-step chain costs {ratio3:.1f}x a 1-step chain for the same question")

    fig.tight_layout()
    fig.savefig(CHART_PATH, dpi=140)
    print(f"wrote {CHART_PATH.name}")


if __name__ == "__main__":
    main()
