# Before MAKE 2: Get a Local LLM Running

**This is not part of the MAKE 2 assignment.** It is the setup you do *first*, the same
way MAKE 0 got your environment working before MAKE 1 assumed it. There is nothing to
measure here and nothing to push. The finish line is simple:

> You can run a local model from the command line, and you can call it from Python.

When both of those work, you are ready for MAKE 2.

Everything here runs on **your own hardware**. There is no API key, no bill, no cloud.
The model runs on your machine. That is the entire point of this module — you are about
to watch a small model that *you* are paying for (in RAM and seconds, not dollars)
struggle to produce clean JSON, and then you are going to make it succeed.

---

## 1. What Ollama is

Ollama is a small program that downloads open-source LLMs and serves them on your machine
at `http://localhost:11434`. You talk to it two ways:

- **From the terminal** — `ollama run <model>` for a chat session.
- **From Python** — the `ollama` package, which posts to that local address.

Both talk to the same running service. The terminal is for you to poke at the model by
hand. Python is how MAKE 2 will drive it.

---

## 2. Install Ollama

- **macOS / Windows:** download the installer from <https://ollama.com/download> and run
  it. On Windows it installs a background service and puts `ollama` on your PATH.
- **Linux:** `curl -fsSL https://ollama.com/install.sh | sh`

Confirm it is alive:

```bash
ollama --version
```

If that prints a version, the service is running. If the command is not found, close and
reopen your terminal (PATH needs a fresh shell), or on Windows check that the Ollama app
is running in the system tray.

---

## 3. The hardware reality (read this — it decides which models you can run)

A local model has to fit in memory to run. Roughly:

| Model size | Approx. RAM/VRAM to run | Runs on |
|---|---|---|
| 1–3B  | 2–4 GB   | Almost anything, including CPU-only laptops |
| 7–8B  | 6–8 GB   | 16 GB machines, modern GPUs |
| 13–14B| 10–16 GB | 24 GB+ machines, dedicated GPUs |
| 30B+  | 24 GB+   | Workstations / servers |

You do **not** need a big machine for MAKE 2. The assignment is built around a small model
that runs on a plain laptop. If you have a bigger machine, you will get to use it — but the
*shared, comparable* part of the assignment uses a model everyone can run.

> **Why this matters for the course:** in MAKE 2 the whole cohort measures the same baseline
> model so the numbers are comparable. If you also have the hardware to run a bigger model,
> that becomes a *second* measurement — "what did more parameters buy me, and what did it
> cost me in latency?" — which is a finding, not a requirement.

---

## 4. The required baseline model (everyone runs this)

MAKE 2 is built around **`llama3.2:3b`**. It is small (~2 GB download, runs in ~3–4 GB of
memory), it exists on every platform, and it runs on CPU if you have no GPU. Pull it now:

```bash
ollama pull llama3.2:3b
```

This downloads once and caches. Subsequent runs are instant.

Then talk to it directly so you know it works:

```bash
ollama run llama3.2:3b
```

Type something. Ask it to "return a JSON object with your name and version." Watch what it
does. (Spoiler: it will probably wrap the JSON in chatter or markdown fences. Hold onto
that annoyance — it is the entire subject of MAKE 2.) Type `/bye` to exit.

---

## 5. Call it from Python

MAKE 2 drives Ollama from Python, so confirm that path works now. Install the package
**into your MAKE 2 virtual environment** (the same venv you use for the whole course):

```bash
pip install ollama
```

Then run this smoke test. Save it as `ollama_smoke.py` anywhere and run it:

```python
import ollama

resp = ollama.chat(
    model="llama3.2:3b",
    messages=[{"role": "user", "content": "Say hello in exactly three words."}],
)
print(resp["message"]["content"])
print("---")
print("eval_count (output tokens):", resp.get("eval_count"))
print("total_duration (ns):", resp.get("total_duration"))
```

If you see a three-ish-word reply and some numbers, **you are done.** The `eval_count` and
`total_duration` fields are the local-model equivalents of the token/latency data you
metered in MAKE 1 — you will use exactly these in MAKE 2 to measure cost in *time* instead
of dollars.

---

## 6. Optional: pick a bigger second model (only if your hardware allows)

If your machine has the memory (see the table above), pull one larger model to use as your
optional comparison in MAKE 2. Any of these are good choices — do **not** pull all of them,
just one that fits:

```bash
ollama pull llama3.1:8b       # ~8 GB machines
ollama pull qwen2.5:7b        # strong at structured output
ollama pull mistral:7b        # a different model family, good for comparison
```

Use `LESSON_pull_models.sh` (next to this file) if you want a guided walkthrough of pulling,
listing, inspecting, and removing models — that script is the basis for the short local-LLM
lesson before MAKE 2.

---

## 7. Housekeeping commands you will want

```bash
ollama list                   # what you have downloaded
ollama ps                     # what is currently loaded in memory
ollama rm <model>             # delete a model to reclaim disk
ollama show llama3.2:3b       # size, parameters, context length, quantization
```

Models live on disk until you remove them. `llama3.2:3b` is small; the bigger ones are not,
so `ollama rm` is how you get your disk back.

---

## Checklist before starting MAKE 2

- [ ] `ollama --version` prints a version
- [ ] `ollama pull llama3.2:3b` completed
- [ ] `ollama run llama3.2:3b` gives you a chat session
- [ ] `pip install ollama` done **in your course venv**
- [ ] the Python smoke test above printed a reply and some numbers

All five checked? Open the MAKE 2 `README.md`.
