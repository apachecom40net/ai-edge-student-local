# Get Started

Welcome to AI Edge.

This document takes you from the link in your inbox to **MAKE 1 running on your machine**. About twenty minutes, most of it spent waiting on `pip`.

It ends at a gate — a script that checks your setup and refuses to wave you through if something is wrong. That is deliberate. Almost every baffling error in this course traces back to a setup problem that was invisible on day one and catastrophic in week seven.

---

## 1. What you are actually buying

Not videos. Videos are how the material gets to you; they are not the thing.

**The product is your repo.** By the end you will have nine working agentic systems, a structured log of several thousand measured LLM calls, a chart for each MAKE, and — the part that matters — your own written findings about what you observed. That repository is a portfolio artifact you can hand to anyone.

Your resume in a jar. Actually, in a repo.

### Three principles. They explain every design decision in this course.

**Build it before the framework hides it.** You will hand-write the agent loop before you meet LangGraph. You will hand-wire tools before you meet MCP. You will build a supervisor before you meet CrewAI. Frameworks are good — but a framework you adopt before you understand the problem it solves is a framework you cannot debug.

**It is probabilistic, so measure it.** This is the sentence the whole course hangs from. You cannot reason about a system whose behavior you have not measured, and LLM systems fail in ways that only show up in aggregate. Every MAKE produces numbers, a chart, and a written finding.

**AI code generation is taught, not banned.** Use Claude, use Cursor, use Copilot. The skill is not typing every character. The skill is *knowing enough to tell when the machine is lying to you* — and you only get that by having built the thing underneath at least once.

### No grades. No exams.

There is nothing to pass. There is a repo that either contains nine working systems or does not. Nobody is going to chase you. The work is the point, and the artifact is the proof.

---

## 2. Step 0 — make your own copy

This is the step people get wrong, and it fails *silently*. Everything works for a week, and then your first `git push` is rejected with a 403 that explains nothing.

So, precisely:

**The link you were sent is a TEMPLATE. It is not your repo. You cannot push to it.**

### Make your copy

Open the link you were given. If it ends in **`/generate`**, it will take you straight to the right page — that URL does exactly one thing, and cloning is not it.

Otherwise, open the template on GitHub and click the green **"Use this template"** button → **Create a new repository**.

- **Owner:** you
- **Name:** anything. `ai-edge` is fine.
- **Private** — you can make it public later, when there's something in it worth showing

GitHub creates the repo *in your account*. Independent, clean history, yours outright. That matters: this repo is going to end up on your resume, and a repo you don't own is not a portfolio piece.

### Clone **your** copy — not the template

When GitHub finishes, **you are looking at your new repo.** Do not go back to the email. Do not reuse the link you were sent.

**Copy the URL out of the address bar in front of you.** That is your repo. That is the one to clone.

In your terminal — PowerShell, Terminal, or bash. **Not** inside Python:

```bash
git clone <the url you just copied>
cd <the folder it made>
```

### Confirm you got the right one

```bash
git remote -v
```

Both lines must show **your** username.

If they show the template's instead, you cloned the wrong thing. **Delete the folder and clone again from your copy.**

Do not try to repair it with `git remote set-url`. A repo made with "Use this template" starts with its own fresh initial commit, so the history you just cloned has no common ancestor with it — git will refuse the push, and the fix is more confusing than starting over. You have not done any work yet. Starting over costs you thirty seconds.

---

## 3. Set up (do this once)

### Make a virtual environment and activate it

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (cmd.exe):**
```
python -m venv .venv
.venv\Scripts\activate.bat
```

Your prompt should now show `(.venv)`. **If it does not, stop.** Nothing below will work. Every mysterious import error in this course traces back to a venv that was not activated.

> **PowerShell users:** if activation fails with *"running scripts is disabled on this system"*, Windows is blocking the script — not a problem with your setup. Fix it once, for your user account only:
>
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```
>
> Then activate again. (`RemoteSigned` allows local scripts and still blocks unsigned downloads. `-Scope CurrentUser` means you are not touching the machine-wide policy, so you don't need admin rights.)

### Install the course package

From the repo root — the directory with `pyproject.toml` in it:

```bash
python -m pip uninstall -y aiedge
python -m pip install -e .
```

Three things worth understanding, because all three will save you an hour later:

**The uninstall first.** It looks pointless — you have not installed anything yet. It is there because if a *copy* of `aiedge` is already sitting in your environment, from an earlier attempt or another checkout, that copy will win the import and your repo will be ignored. Uninstalling something that isn't there is harmless. Failing to uninstall something that is costs an afternoon.

**`-e` means editable.** Pip points at the source instead of copying it — so if you open `aiedge/` and read the code (you should), what you read is what runs. Without `-e`, pip takes a *snapshot* into `site-packages`, and your edits to this repo stop mattering.

**`python -m pip`, not a bare `pip`.** A bare `pip` is whatever your shell finds first on PATH, and it is *not always the Python you are running*. `python -m pip` uses the interpreter that is actually executing right now, so the install cannot land somewhere else. This is the single most common way a virtual environment quietly betrays you.

This step installs pydantic, anthropic, python-dotenv, and matplotlib along with `aiedge`. If you skip it, you get errors that look like they're about something else entirely.

### Prove it worked

```bash
cd make0_the_gate
python check_setup.py
```

Every line must say **PASS**. No API call, costs nothing.

**If anything says FAIL, fix it now.** Do not push past this. Every mysterious error in this course traces back to one of those lines, and it will be *much* harder to diagnose in week seven than it is right now.

Then one real call, about a hundredth of a cent:

```bash
python hello_call.py
```

Read that file closely. It is the only place we hand you the measurement code — in MAKE 1 you write it yourself.

### Your API key

You need an Anthropic API key. This is separate from a Claude.ai subscription — a Pro or Max plan does **not** give you API access, and the API is billed separately.

**1. Get one.** Go to **[console.anthropic.com](https://console.anthropic.com)** → sign in → **API Keys** → **Create Key**. Copy it immediately; the console will not show it to you again.

You'll also need credit on the account (**Billing → add credits**). The whole course costs a few dollars. MAKE 1 is 24 calls, well under a dime.

**2. Put it in `.env`.** In the **repo root** — the directory with `pyproject.toml` in it, *not* inside a MAKE folder. There's a `.env.example` sitting there as a starting point:

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Then open `.env` and replace the placeholder so it reads:

```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

One line. **No quotes, no spaces around the `=`, no trailing space.** All three of those break it silently.

**3. Confirm git is ignoring it.**

```bash
git check-ignore -v .env
```

That must print a matching rule. If it prints *nothing*, `.gitignore` is not protecting you — **fix that before you ever run `git add`**. A key pushed to a public repo is found by scraping bots in minutes, and it is your bill.

`check_setup.py` verifies this for you, which is the main reason it exists.

> **Already have `ANTHROPIC_API_KEY` set machine-wide?** From Claude Code, or another project? Then your code will appear to work *without* a `.env` — and you'll get a nasty surprise on the next machine, or after someone else clones your repo. Make the `.env` anyway. The course expects it, and it's the portable thing.
>
> `.env` wins over the environment variable in this course; every script loads it with `override=True`, so what's in the file is what runs. That's deliberate — it means the thing you can *see* is the thing that's happening.

---

## 4. The contract: we own the schema, you own the measurement

This is the one design decision worth understanding before you write any code, because it shapes all nine assignments.

**We give you `LogWriter`.** It knows the shape of a log record, validates it, and appends it to `log.jsonl`. You do not get to invent your own log format — because in MAKE 6 you will compare your MAKE 6 numbers to your MAKE 1 numbers, and if the fields drifted, that comparison is worthless. Worse: nobody could ever pool your results with anyone else's.

**You write `measure()`.** About fifteen lines: time the call, read the token counts off the response, compute the cost, hand the facts to `LogWriter`.

We could have written `measure()` for you. We deliberately did not — because "measure the thing" is the entire point of this course, and you cannot learn a reflex by calling someone else's function. Those fifteen lines are the habit that every later MAKE depends on. Write them once, by hand, and you will never again ship an LLM feature without knowing what it costs.

> **We own the contract. You own the measurement.**

Two helpers you will use constantly:

```python
from aiedge import show_spec, validate_make

show_spec(1)        # what does MAKE 1 require in `extra`?
validate_make(1)    # is my log.jsonl actually compliant? run BEFORE you push
```

`validate_make()` is self-service. Run it, fix what it complains about, run it again. Nobody is waiting to catch your mistakes; the tool is right there.

---

## 5. Run MAKE 1

```bash
cd make1_the_raw_call
python run_experiment.py
```

**It will crash.** On purpose:

```
NotImplementedError: measure() is the assignment.
```

That is the assignment. Open `run_experiment.py`, find `measure()`, and read the docstring — it walks you through all seven steps. Then write it.

When it works, you get 24 calls: 2 models × 2 system prompts × 3 temperatures × padded/unpadded. It costs a few cents.

Then:

```bash
python visualize.py
```

You will get a chart. **It is a bad chart** — one gray scatter with a title that says "Data." That is also on purpose. Nobody should be stranded at a blank page, but nobody should mistake the floor for the ceiling either. Your job is to make it *answer something*.

The rule: **the title of each panel must state the conclusion, not the contents.**

- Bad: "Cost by Model"
- Good: "Sonnet costs 3.2× haiku for the same answer"

If you cannot write a conclusion in the title, you do not have a finding — you have a picture. Go look harder.

Use an AI assistant to write the matplotlib. You are not being tested on remembering the arguments to `plt.subplots`. You *are* being asked to know what you want to see before you ask for it, and to notice when the machine hands you a chart that is subtly wrong.

Then fill in `FINDINGS.md`, and:

```bash
python -c "from aiedge import validate_make; validate_make(1)"
git add -A && git commit -m "MAKE 1" && git push
```

**What you will discover:** one of these numbers is going to bother you. It should. Multiply it by ten thousand users a day and you will understand why this course starts here instead of with an agent framework.

---

## 6. What a finished MAKE looks like

Every MAKE, all nine, produces the same four things:

| | |
|---|---|
| **Working code** | It runs. It makes real calls. |
| **`log.jsonl`** | Validated. `validate_make(n)` returns OK. |
| **A chart** | Titles state conclusions. |
| **`FINDINGS.md`** | *What did you observe, and what surprised you?* |

The FINDINGS file is not busywork and it is not a lab report. It is the difference between having run an experiment and having learned something. Write it in your own voice. Write down the thing that surprised you, especially if it makes you look naive — that is the sentence you will remember in a year.

---

## 7. When it breaks

A handful of errors account for nearly everything. Learn to read them — the skill of reading a traceback for *what it actually says* is worth more than any single fact in this course.

### `ModuleNotFoundError: No module named 'pydantic'`

...on a line inside `aiedge/schema.py`.

Read that traceback closely. `aiedge` **was found** — Python got all the way into `schema.py` before it broke. What's missing is one of `aiedge`'s **dependencies**. You never ran the install, or you ran it into a different interpreter.

```bash
python -m pip install -e .        # from the repo root
```

*But if it was never installed, why did `import aiedge` work at all?* Because **Python puts the current directory on `sys.path`**. Standing in the repo root is enough to find the `aiedge/` *folder*. It looks installed. It isn't. It only falls over when that folder reaches for pydantic.

The tell: `cd make1_the_raw_call` and the same import now says `No module named 'aiedge'`. Different error, same cause.

### `ModuleNotFoundError: No module named 'aiedge'`

The package is not installed *in the environment you are currently using*.

```bash
which python      # Windows: where.exe python
which pip         # Windows: where.exe pip
```

Both must point inside `.venv`. If they disagree with each other, your install went somewhere you aren't. Activate the venv and use `python -m pip install -e .` — never a bare `pip`.

### `ImportError: attempted relative import with no known parent package`

You ran a file *inside* the package directly — something like `python aiedge/writer.py`.

Don't. Those are library modules; they get **imported**, not executed. The line `from .schema import LogEntry` inside `writer.py` only has meaning when `writer.py` is loaded *as part of the `aiedge` package*. Run your experiment scripts instead, and let them import `aiedge`.

### `ValueError: LogWriter REFUSED this record`

Working as designed. `LogWriter` rejects malformed records at the moment you write them, rather than letting a bad line sit in your log until you are building the chart and cannot figure out why the numbers are wrong.

Read the complaint underneath — it names the field and the problem. A log line that does not conform is worse than no log line at all.

### And one habit

Run `validate_make(n)` **before** you push, not after. It is there so that you never have to wonder whether your log is good.

---

## 8. The map

| MAKE | You build | You measure |
|---|---|---|
| **0** | Setup, one logged call | The four pillars work |
| **1** | The raw call | Tokens, latency, cost — across models, temps, prompts, padding |
| **2** | Structured output + retrieval | Parse rate, retrieval hit-rate, context cost |
| **3** | Chaining, tools, MCP | Tool-selection accuracy, the tool-definition token tax |
| **4** | Guardrails, human-in-the-loop | Gate catch-rate — and whether the exploit still fires |
| **5** | Multi-agent orchestration | Single vs. supervisor, parallelization, handoff cost |
| **6** | Evaluation and regression | Drift, cost-quality tradeoff, judge-vs-human agreement |
| **7** | Capstone — your own system | You design the measurements |

MAKE 7 ends with a one-on-one session with Dr. C. Bring the thing you built and the thing you want to build next.

---

> Nothing is a mistake. There's no win and no fail, there's only MAKE!
>
> — Sister Corita Kent, Rule 6

That is why we call them MAKEs.
