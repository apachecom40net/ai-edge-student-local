"""
MAKE 1 -- VISUALIZE

Run this and you will get a chart. It is a bad chart.

    python visualize.py

It plots every call as a dot: tokens on one axis, cost on the other. It has no
colors, no grouping, no legend, and a title that tells you nothing. You cannot
learn a single thing from it, which is precisely the point -- it is a floor, not
a ceiling. Nobody should be stranded at a blank page.

YOUR JOB: make it good.

Not "make it prettier." Make it ANSWER SOMETHING. A chart earns its place by
settling a question, and you should be able to say what the question was.

Three questions your log can answer right now:

    1. What is the sonnet tax? Same prompt, same everything -- what multiple of
       haiku's cost is sonnet's cost?

    2. Does temperature change length? You have three temperatures and the
       output token count for each. Does the model get chattier as it heats up?

    3. What does irrelevant context cost? You have padded and unpadded runs of
       the SAME prompt producing the SAME answer. Compare the bill.

Use an AI assistant to write the matplotlib. You are not being graded on
remembering the arguments to `plt.subplots`. You ARE being asked to know what
you want to see before you ask for it -- and to notice when the machine hands
you a chart that is subtly wrong.

RULE: the title of each panel must state the CONCLUSION, not the contents.

    Bad:   "Cost by Model"
    Good:  "Sonnet costs 3.2x haiku for the same answer"

If you cannot write a conclusion in the title, you do not yet have a finding --
you have a picture. Go look harder.
"""

import matplotlib

matplotlib.use("Agg")   # write to a file; no display needed
import matplotlib.pyplot as plt

from aiedge import LogWriter, here

# Same anchoring as run_experiment.py -- find the log next to THIS script,
# not next to wherever the shell happens to be.
HERE = here(__file__)
rows = LogWriter.read(assignment="a1", path=HERE / "log.jsonl")

if not rows:
    raise SystemExit(
        "log.jsonl has no a1 rows. Run run_experiment.py first."
    )

# ---- the bad chart --------------------------------------------------------
x = [r["input_tokens"] + r["output_tokens"] for r in rows]
y = [r["cost_usd"] for r in rows]

fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(x, y)
ax.set_xlabel("tokens")
ax.set_ylabel("cost")
ax.set_title("Data")          # <-- a title that says nothing. Fix this.

fig.tight_layout()
fig.savefig(HERE / "make1_chart.png", dpi=140)
print(f"wrote make1_chart.png  ({len(rows)} calls)")
print("Now go make it say something.")
