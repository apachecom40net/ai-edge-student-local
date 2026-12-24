# The Contract

**We own the schema. You own the measurement.**

This one decision shapes all seven assignments. It's worth ten minutes.

## What we give you

**`LogWriter`** (`aiedge/writer.py`) — it knows the shape of a log record, validates it, and appends it to `log.jsonl`.

Append-only, on purpose. You cannot quietly rewrite history to make a chart look better. **The log is evidence.**

It **refuses** malformed records. That's not hostility — it's the writer doing its job. A log line that does not conform is *worse than no log line*, because you will not notice it until you're building the chart and the numbers are wrong and you have no idea why.

## What you write

**`measure()`** — about fifteen lines. Time the call, read the token counts off the response, compute the cost, hand the facts to `LogWriter`.

We obviously *have* this code. We deliberately did not give it to you.

If we hand you a harness, this assignment collapses into a nested for-loop and you learn nothing. The reflex — **time the call, read the usage, write it down** — only forms if you build it with your hands. Once. And then you have it for life, and you will never again ship an LLM feature without knowing what it costs.

## Why you don't get to invent your own log format

Two reasons, and they both bite later:

1. **In MAKE 6 you compare your MAKE 6 numbers to your MAKE 1 numbers.** If your field was called `temp` in January and `temperature` in March, that comparison is garbage.

2. **The feedback program pools many students' logs.** That only works if there is exactly one schema.

> **Standardization is the price of shared analysis.**

## The double-duty

```python
from aiedge import LogEntry
print(LogEntry.model_json_schema())
```

That emits a **JSON Schema**.

In MAKE 3 you'll define your first tool — and a tool definition *is a JSON Schema describing its inputs*.

You will have built the shape of a tool before you knew the word for it. That's not a coincidence. That's the course.

## The `extra` slot

Each MAKE requires specific fields in `extra`. **We name the fields and the types. You write the code that extracts them.**

Naming was never the hard part. Counting `tool_def_tokens` is the hard part. Building ground truth so that `tool_correct` *means* something is the hard part.

```python
from aiedge import show_spec, validate_make
show_spec(3)        # what does MAKE 3 want?
validate_make(3)    # is my log compliant? run BEFORE pushing.
```

## `correctness`

Three values: `"unk"`, `"pass"`, `"fail"`.

`"unk"` is legal **only through MAKE 1**. From MAKE 2 on, you must decide, for every call: *did this actually do the job?*

We're not going to let you avoid judging your own output for seven assignments.
