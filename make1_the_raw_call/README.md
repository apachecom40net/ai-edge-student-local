# MAKE 1 — The Raw Call

No framework. No agent. No tools. **One function, called twenty-four times, with one thing changed each time.**

This is the floor of everything that follows. You cannot reason about an agent's cost until you can reason about a single call's cost.

## Run it

Setup done and MAKE 0 passing? Then:

```bash
cd make1_the_raw_call
python run_experiment.py
```

(If not — [GET_STARTED.md](../GET_STARTED.md) for setup, then [MAKE 0](../make0_the_gate/) for the gate. Do not skip the gate.)

It will crash immediately with `NotImplementedError`. **That is the assignment.**

## The assignment

Open `run_experiment.py`. Find `measure()`. It is a stub with a seven-step docstring. Write it — about fifteen lines.

It must: time the call, read `resp.usage.input_tokens` and `resp.usage.output_tokens`, compute the cost with `price_of()`, and return a dict.

Do **not** estimate tokens by counting words. The API tells you the truth. Print `resp.usage` once and look at it with your own eyes.

## The matrix

| Axis | Values |
|---|---|
| Model | haiku, sonnet |
| System prompt | terse, verbose |
| Temperature | 0.0, 0.7, 1.0 |
| Context padding | off, on |

**24 calls.** A few cents.

The padding is irrelevant text prepended to the system prompt. The answer will not change. Watch what happens to the bill.

## Then visualize

```bash
python visualize.py
```

You get a bad chart. On purpose — a floor, not a ceiling. Your job is to make it **answer something**.

**Rule: the title of each panel states the CONCLUSION, not the contents.**

- Bad: `"Cost by Model"`
- Good: `"Sonnet costs 3.2x haiku for the same answer"`

If you can't write a conclusion in the title, you don't have a finding — you have a picture.

Three questions your log can already answer:
1. What is the sonnet tax? Same prompt, same everything — what multiple of haiku's cost?
2. Does temperature change length?
3. What does irrelevant context cost, for an identical answer?

Use an AI assistant to write the matplotlib. You are not being tested on `plt.subplots` arguments. You *are* being asked to know what you want to see before you ask for it.

## Submit

Your `log.jsonl` must carry these `extra` fields on every row:

| Field | Type |
|---|---|
| `temperature` | float |
| `sys_id` | str |
| `model_tier` | str |
| `context_padding_tokens` | int |

`correctness="unk"` is legal here. **This is the last MAKE where it is.**

Before you push:

```bash
python -c "from aiedge import validate_make; validate_make(1)"
```

Fix whatever it complains about. Then commit **the code, `log.jsonl`, your chart, and `FINDINGS.md`.**

```bash
git add -A && git commit -m "MAKE 1" && git push
```

## What you should discover

One of these numbers is going to bother you. It should. Now multiply it by ten thousand users a day.
