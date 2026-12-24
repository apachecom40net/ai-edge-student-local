# MAKE 2 — Findings

*Fill in each section below. Replace every `___` and answer each `>` prompt with
what your own `log.jsonl` actually shows. Use numbers from YOUR runs, not what you
expected to happen. This file is graded for evidence, not for length.*

---

## 1. The reliability ladder — what each tier bought

Fill in from your data (baseline model `llama3.2:3b`):

| Tier | parse_ok rate | schema_valid rate | correctness (pass) rate |
|------|--------------:|------------------:|------------------------:|
| prompted    | ___% | ___% | ___% |
| json_mode   | ___% | ___% | ___% |
| constrained | ___% | ___% | ___% |

> In one sentence: how much did parse reliability improve from tier 1 to tier 3,
> and at which tier did syntactically-valid JSON become guaranteed?

___

## 2. parse_ok is not correctness

The whole point of having two fields.

> Find a specific row (give the email_id and tier) where `parse_ok = true` but
> `correctness = fail`. What did the model get WRONG even though the JSON parsed
> fine? (Look at the traps: sarcasm, "P1"/"sev-1" jargon, oblique or absent age.)

___

> Which single field — name, age, priority, or issues — was the most common
> source of correctness failures for you? Why do you think that field was hardest?

___

## 3. The cost of reliability

> What happened to latency (or output tokens) as you climbed the tiers? Put
> numbers to it: median latency at tier 1 vs tier 3.

___

> Constrained decoding (tier 3) guarantees the shape. Was it the SLOWEST tier for
> you? By how much? State the tradeoff in one sentence a manager would understand.

___

## 4. Variance — the local model is nondeterministic

You ran each email `REPEATS` times.

> Pick one email + tier where repeated runs did NOT all agree. What was the spread
> (e.g. 3/5 passed)? What does that tell you about trusting a single run?

___

## 5. The traps (optional but encouraged)

> Pick one planted-trap email (sarcasm e04, jargon e06, no-age e03/e15, someone-
> else's-age e07, anonymous e12). Did any tier handle it correctly? Did the
> stronger enforcement of tier 3 help with CONTENT here, or only with shape?

___

## 6. (If you ran an optional second model)

> Did the bigger model buy you higher correctness? What did it cost in latency?
> Was the extra hardware worth it for this task?

___

## 7. One thing that surprised you

> The finding you didn't expect. One or two sentences.

___
