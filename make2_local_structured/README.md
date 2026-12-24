# MAKE 2 — Structured Output, Measured Locally

You will make a small **local** model (running on your own machine via Ollama)
extract clean, structured data from messy support emails — and you will measure
exactly how reliable it is at three escalating tiers of output enforcement, and
what that reliability costs you.

**Before you start this MAKE, complete `PREREQ_ollama.md`.** MAKE 2 assumes you
already have Ollama installed and `llama3.2:3b` pulled. If `ollama run llama3.2:3b`
doesn't work yet, go do that first — it's not part of this assignment.

---

## The idea

A frontier model hides sloppy prompting. A small local model does not. You are
going to feel that difference directly: ask a 3B model for JSON in plain English
and it will hand you chatter, markdown fences, and the wrong words for the right
field. Then you'll tighten the screws in two stages and watch reliability climb —
while latency climbs with it.

Three tiers, all hand-wired against Ollama (no framework doing it for you):

1. **`prompted`** — ask for JSON in the prompt; parse it yourself. The model is
   free to misbehave.
2. **`json_mode`** — `format="json"`. Syntactically valid JSON is now guaranteed.
   The *shape* still isn't.
3. **`constrained`** — `format=<the JSON Schema your Pydantic model emits>`.
   Generation is constrained to your schema. Valid shape is guaranteed; only the
   *content* can still be wrong.

You measure two different things and keep them separate:
- **`parse_ok`** — mechanical. Did valid JSON come back?
- **`correctness`** — judgment. Did the extracted fields match the answer key?

The gap between those two is the lesson.

---

## What you build

Open `run_experiment.py`. Everything is provided **except `measure()`** — the
~15-line function that sends one extraction to the local model, times it, reads
Ollama's token/duration fields, parses the result, grades it against the shared
answer key, and writes one `LogEntry`. The parser, the grader, the corpus loader,
the Pydantic schema, and the tier loop are all done for you. Do not change the
schema or the grader — the whole cohort shares them so results are comparable.

The corpus (`corpus/emails.jsonl`) and its answer key ship with this repo. You do
not write the emails; you measure against them.

---

## What you submit (three artifacts, in your repo)

1. **`log.jsonl`** — one row per (tier × email × repeat). This is your proof of work.
2. **A chart** — start from `visualize.py` (it makes one weak chart out of the box),
   then make it tell the whole story. Use your AI assistant. Save the improved
   figure into the repo.
3. **`FINDINGS.md`** — filled in with numbers from YOUR log, not a blank template.

---

## Run it

```bash
# 0. prerequisite done? (Ollama installed, llama3.2:3b pulled, `pip install ollama`)
# 1. write measure() in run_experiment.py
python run_experiment.py         # runs the local model across all tiers
python visualize.py              # makes the starter chart; then improve it
```

Then check yourself **before pushing**:

```bash
python check_make.py 2
# or, schema-only:
python -c "from aiedge.specs import validate_make; validate_make(2)"
```

`validate_make(2)` confirms your log has the required `extra` fields with the right
types, no lingering `"unk"` correctness (MAKE 2 is where correctness becomes real),
and enough coverage that your tiers actually varied.

---

## The `extra` fields this MAKE records

Your `measure()` must put these on every `LogEntry.extra`:

| field | type | meaning |
|---|---|---|
| `tier` | str | `"prompted"` / `"json_mode"` / `"constrained"` |
| `model_name` | str | the local model used (e.g. `llama3.2:3b`) |
| `email_id` | str | which corpus email (e.g. `"e04"`) |
| `parse_ok` | bool | did valid JSON come back? |
| `schema_valid` | bool | did it satisfy the Pydantic schema (enum included)? |
| `field_accuracy` | float | fraction of fields matching the key, 0.0–1.0 |
| `retry_count` | int | how many cleanup attempts the parser needed |

`correctness` is now **real**: `"pass"` iff `schema_valid` and `field_accuracy == 1.0`,
else `"fail"`. No more `"unk"`.

---

## The cost promise still holds

This entire module runs on your machine. It costs **time, not dollars.** If your
laptop is modest, the baseline `llama3.2:3b` is all you need. If you have the
hardware, set `OPTIONAL_MODEL` and get a second data point for free.
