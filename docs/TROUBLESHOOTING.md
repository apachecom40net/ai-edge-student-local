# Troubleshooting

A handful of errors account for nearly everything. Learn to read them.

The first three are honest: something is missing, and Python says so. The fourth is the nasty one, because **nothing looks broken.** `pip` says the package is installed. `import` succeeds. And you are still running the wrong code.

## `ModuleNotFoundError: No module named 'pydantic'`

...on a line inside `aiedge/schema.py`.

Read that carefully: `aiedge` **was found**. Python got all the way into `schema.py` before it broke. What's missing is one of `aiedge`'s **dependencies**.

That means you never ran the install — or you ran it into a different interpreter.

```bash
python -m pip install -e .        # from the repo root
```

**Why it found `aiedge` anyway, if you never installed it:** Python puts **the current directory on `sys.path`**. Standing in the repo root is enough for `import aiedge` to find the `aiedge/` *folder*. It looks installed. It isn't. It only falls over when that folder tries to import pydantic, which nobody ever installed.

The tell: `cd make1_the_raw_call`, and the same import now says `No module named 'aiedge'`. Different error, same root cause. You never installed the package.

That `cd` is a useful instrument in general. **Standing in the repo root hides install problems**, because the repo itself is on `sys.path` and satisfies the import no matter what state your environment is in. Move down one directory and the environment has to answer for itself. If a thing works in the root and breaks in a MAKE folder, the environment was never really set up — see the stale-copy section below for the other way this bites.

## `ModuleNotFoundError: No module named 'aiedge'`

The package is not installed **in the environment you are currently using**.

```bash
which python      # Windows: where.exe python
which pip         # Windows: where.exe pip
```

Both must point *inside* `.venv`. If they disagree — `python` in the venv, `pip` somewhere else — your install went to the wrong place.

```bash
source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
python -m pip install -e .     # from the repo root, where pyproject.toml lives
```

**Use `python -m pip`, not a bare `pip`.** A bare `pip` is whatever the shell finds first on PATH, which may not be the Python you're running. `python -m pip` uses the interpreter that is *actually executing* — it cannot drift. On Windows especially, this one line prevents most of the pain.

### The version of this that lies to you

Sometimes `pip install aiedge` reports **`Requirement already satisfied`** — and then `import aiedge` *still* fails. Or worse: it succeeds, and your edits to the package do nothing at all.

That is a **stale copy** in `site-packages`, and it deserves its own section.

## `Requirement already satisfied` — but the import still fails, or your edits do nothing

This is the one that costs people an afternoon, because every signal says you are fine.

There are two ways to install a package from source, and they behave very differently:

| Command | What it does |
|---|---|
| `pip install .` | **Copies** the package into `site-packages`. A snapshot. It does not track this repo. |
| `pip install -e .` | **Points** `site-packages` back at this repo. Editable. The code you read is the code that runs. |

If you (or a tool, or an earlier attempt) ever ran the first one, there is now a **copy** of `aiedge` sitting in `site-packages` that has nothing to do with the files in front of you. And it will win the import.

Two symptoms, one cause:

- **You edit `aiedge/writer.py`, and nothing changes.** Of course not — you are running the copy.
- **`pip` says it is installed, and `import aiedge` fails anyway.** The copy is stale, half-written, or from a broken install. pip's *metadata* survived; the *code* did not.

Ask Python where it actually got the package:

```bash
python -c "import aiedge; print(aiedge.__file__)"
```

**That path must be inside this repo.** If it contains `site-packages`, you are running a copy.

One caution: run that command from a **MAKE subdirectory**, not the repo root. Standing in the root puts the repo on `sys.path`, so the repo copy wins and the stale copy hides. Move one directory down and the truth comes out — which is exactly why this bug tends to surface the first time you `cd` into a MAKE folder.

The fix, from the repo root:

```bash
python -m pip uninstall -y aiedge
python -m pip install -e .
```

**The uninstall is not optional.** Installing again on top of a copy can leave the copy in place, still winning. Remove it first.

`check_setup.py` checks this for you. It is the check that asks *"is the `aiedge` you just imported the one in this repo?"* — a different question from *"is `aiedge` installed?"*, and the reason those two questions are different is the whole content of this section.

## `ImportError: attempted relative import with no known parent package`

You ran a file **inside** the package directly — something like `python aiedge/writer.py`.

Don't. Those are **library modules**. They get *imported*, not *executed*.

The line `from .schema import LogEntry` inside `writer.py` only has meaning when `writer.py` is loaded *as part of the `aiedge` package*. The leading dot means "my sibling in this package" — and if you run the file directly, Python doesn't know it's in a package at all, so there is no sibling to find.

Run your experiment scripts. Let *them* import `aiedge`.

## `ValueError: LogWriter REFUSED this record`

Working as designed.

`LogWriter` rejects malformed records **at the moment you write them**, instead of letting a bad line sit quietly in your log until you're building the chart and cannot work out why the numbers are wrong.

Read the complaint underneath — it names the field and the problem.

## `TypeError: 'list' object has no attribute 'text'`

`resp.content` is a **list of blocks**, not a string.

```python
text = resp.content[0].text
```

Everyone hits this once. Better here, in a 24-call script, than in MAKE 5 with a supervisor running.

## `validate_make(n)` says a field is missing or the wrong type

```bash
python -c "from aiedge import show_spec; show_spec(1)"
```

Common one: `temperature` must be a `float`. `float(temp)`, not `temp`.

## Token counts look wrong

You estimated them by counting words. Don't. **The API tells you.**

```python
print(resp.usage)     # do this once. look at it with your own eyes.
```

## `KeyError: No price on file for ...`

Your model isn't in the `PRICES` table in `aiedge/schema.py`. Add it — and say so in your FINDINGS, because it means your costs aren't comparable to anyone else's until you do.

## Cost is $0.00

Same cause as above, or you never actually made a call.

## 429 rate limit

You're firing calls too fast. The `time.sleep(0.3)` in the loop is there for a reason.

Failures are **data**. If calls failed, say so in FINDINGS and say what you did about it.

---

## The habit

Run `validate_make(n)` **before** you push, not after.

```bash
python -c "from aiedge import validate_make; validate_make(1)"
```

---

# Platform-specific

The code is platform-neutral — paths go through `pathlib`, nothing shells out. But your *shell* is not neutral, and that's where the friction is.

## Windows — PowerShell

### `.venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled`

Windows blocking the script. Not your setup. Fix it once, for your account only:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

`RemoteSigned` allows local scripts and still blocks unsigned downloads. `-Scope CurrentUser` means no admin rights needed and no machine-wide change.

### `python` opens the Microsoft Store

Windows ships a stub that hijacks `python` when no real Python is installed. Either install Python from **python.org** (tick **"Add Python to PATH"** during install), or disable the stub:

**Settings → Apps → Advanced app settings → App execution aliases** → turn off `python.exe` and `python3.exe`.

### `where.exe python` and `where.exe pip` disagree

Classic. Your shell resolves `pip` to a different Python than the one running your code.

**Always use `python -m pip`.** It cannot drift — it uses the interpreter that is actually executing.

### Long path errors

Rare, but real if you cloned into something deep like `C:\Users\...\OneDrive\Documents\Projects\...`. Clone somewhere shallow — `C:\dev\ai-edge` — or enable long paths:

```powershell
git config --system core.longpaths true
```

### Spaces in the path

`C:\AI.Projects\Berkeley.AgenticAI Course\...` works fine — Python and git handle it. But if you're pasting commands together, **quote the path**:

```powershell
cd "C:\AI.Projects\Berkeley.AgenticAI Course\ai-edge"
```

## Windows — WSL / Git Bash

Both work. One rule: **pick one and stay in it.**

A venv created in PowerShell has `Scripts\`, a venv created in WSL has `bin/` — they are not interchangeable. If you make the venv in WSL and then try to activate it from PowerShell, nothing will work and the error will not tell you why.

If you switch, delete `.venv` and rebuild it in the new shell.

## macOS

### `python: command not found`

macOS has `python3`, not `python`.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**After activation, `python` works** — the venv puts it on PATH. That's one more reason activation is not optional.

### `externally-managed-environment` error from pip

You're installing outside a venv, and Homebrew's Python is protecting itself. **Correct response: activate the venv.** Do *not* reach for `--break-system-packages` — that flag exists to let you make a mess of your system Python, and you don't want to.

### Matplotlib window never appears

Expected. `visualize.py` uses the `Agg` backend and writes a **PNG file** — it never opens a window. Look for `make1_chart.png` next to the script.

## All platforms

### `log.jsonl` seems empty, but I can see it right there

Fixed as of the current version — logs and charts anchor to the *script's* directory, not your shell's. If you're on an older copy of the repo, this is why `python make1_the_raw_call/run_experiment.py` (from the root) and `python run_experiment.py` (from inside) wrote to two different places.

Pull the latest template.
