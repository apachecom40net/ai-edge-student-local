"""
MAKE 2 -- VISUALIZE

Run this and you will get a chart. It is a weak chart.

    python visualize.py

It draws ONE bar: parse_ok rate by tier. No schema_valid, no correctness, no cost,
no spread. It runs so you are never stranded at a blank page -- and it is nowhere
near good enough to submit.

YOUR JOB: make it say the whole thing.

The story your log.jsonl already contains:

    1. The reliability ladder. Put parse_ok, schema_valid, and correctness side by
       side per tier. They FAN OUT on tier 1 (parses but wrong) and CONVERGE by
       tier 3. That gap between "parsed" and "correct" is the entire lesson.

    2. The cost of reliability. Tier 3 is the most reliable -- what did it cost you
       in latency (or output tokens)? Plot it. Reliability is not free.

    3. Variance. You ran REPEATS runs per email. A local model is nondeterministic;
       a single number hides the spread. Show error bars, or a box/strip plot.

    4. (If you ran OPTIONAL_MODEL) baseline vs. bigger model on the same axes.

RULE, same as MAKE 1: each panel's title must state the CONCLUSION, not the
contents. "Parse rate by tier" is a label. "JSON mode guarantees parsing but not
correctness" is a finding.
"""

from collections import defaultdict

import matplotlib

matplotlib.use("Agg")   # write to a file; no display needed
import matplotlib.pyplot as plt

from aiedge import LogWriter, here

HERE = here(__file__)
rows = LogWriter.read(assignment="a2", path=HERE / "log.jsonl")

if not rows:
    raise SystemExit("log.jsonl has no a2 rows. Run run_experiment.py first.")

# ---- the weak chart -------------------------------------------------------
ok = defaultdict(int)
n = defaultdict(int)
for r in rows:
    tier = r.get("extra", {}).get("tier", "?")
    n[tier] += 1
    if r.get("extra", {}).get("parse_ok"):
        ok[tier] += 1

tiers = [t for t in ["prompted", "json_mode", "constrained"] if t in n]
rates = [100.0 * ok[t] / n[t] if n[t] else 0 for t in tiers]

fig, ax = plt.subplots(figsize=(7, 5))
ax.bar(tiers, rates)
ax.set_ylabel("parse_ok rate (%)")
ax.set_ylim(0, 100)
ax.set_title("Parse rate by tier")   # <-- a title that states no conclusion. Fix it.

fig.tight_layout()
fig.savefig(HERE / "make2_chart.png", dpi=140)
print(f"wrote make2_chart.png  ({len(rows)} rows)")
print("This is the floor. Make it tell the whole story (see the docstring).")
