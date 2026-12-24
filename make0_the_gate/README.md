# MAKE 0 — The Gate

Four pillars. If any one is broken, everything downstream fails in a way that looks like a *different* problem.

So we check them now, in week one, instead of in week seven.

## Before you run this

**Setup lives in [GET_STARTED.md](../GET_STARTED.md), §3.** Go do that first — venv, install, key. It's one page.

It lives there and nowhere else, deliberately. Setup instructions in two places means one of them is stale, and that's the one somebody follows.

## Run the gate

```bash
python check_setup.py      # no API call. costs nothing.
python hello_call.py       # one real call. ~$0.0001.
```

Every line of `check_setup.py` must say **PASS**.

| Pillar | Why it bites you later |
|---|---|
| **venv** | The single largest source of "but it worked yesterday." |
| **The install** | Not just `aiedge` — its *dependencies* too. |
| **API key in `.env`** | And `.env` in `.gitignore`. Always. |
| **git / GitHub** | Your repo *is* the product. |

## The trap this gate exists to catch

Skip the install, run `python -c "import aiedge"` **from the repo root**, and it appears to work.

It isn't working. Python puts the **current directory on `sys.path`** — so standing in the root is enough to find the `aiedge/` *folder*. Nothing is installed. You find out when it reaches for pydantic and dies, or — more confusingly — when you `cd` into a MAKE directory and the identical import now can't find `aiedge` at all.

Two different errors. One cause. `check_setup.py` catches both, which is the entire reason it exists.

Stuck? → [docs/TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md)

## `hello_call.py`

The **only** place in this course where we hand you the measurement code.

Read it closely. In MAKE 1 you write those lines yourself, and that is the point.

## Submit

```bash
git add -A && git commit -m "MAKE 0" && git push
```

Commit `log.jsonl`. Go to [MAKE 1](../make1_the_raw_call/).
