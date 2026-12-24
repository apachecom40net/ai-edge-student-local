#!/usr/bin/env bash
# =============================================================================
# LESSON_pull_models.sh
#
# A guided tour of using Ollama to download and manage local models.
# This is the script behind the short "local LLMs" lesson you watch BEFORE
# MAKE 2. It is meant to be READ and RUN one section at a time, not fired off
# all at once. Each section pauses so you can see what happened.
#
# Nothing here costs money. Every model runs on your own machine.
#
# HOW TO RUN:
#   macOS / Linux:      bash LESSON_pull_models.sh
#   Windows:            run it in Git Bash or WSL, OR just read it and type the
#                       commands into PowerShell yourself — they are identical
#                       (Ollama commands are the same on every platform).
#
# The script never deletes anything without asking.
# =============================================================================

set -u  # error on unset variables; we deliberately do NOT set -e so a failed
        # optional pull doesn't abort the whole lesson.

pause() {
  echo
  read -r -p ">>> $1  (press Enter to continue) "
  echo
}

hr() { printf '%.0s-' {1..70}; echo; }

# -----------------------------------------------------------------------------
# 0. Is Ollama even here?
# -----------------------------------------------------------------------------
hr
echo "STEP 0 — Confirm Ollama is installed and the service is running."
hr
if ! command -v ollama >/dev/null 2>&1; then
  echo "  Ollama is not on your PATH."
  echo "  Install it from https://ollama.com/download and re-run this script."
  echo "  (On Windows, make sure the Ollama app is running in the system tray.)"
  exit 1
fi
ollama --version
echo
echo "Good. 'ollama' is on your PATH and answering."
pause "Next: see what models (if any) you already have"

# -----------------------------------------------------------------------------
# 1. What do I already have?
# -----------------------------------------------------------------------------
hr
echo "STEP 1 — List models already downloaded to this machine."
hr
echo "\$ ollama list"
ollama list
echo
echo "If this is your first time, the list may be empty or nearly so."
echo "The NAME column is what you pass to 'ollama run' and to Python."
echo "The SIZE column is disk usage — worth watching as you pull more."
pause "Next: pull the required MAKE 2 baseline model (llama3.2:3b)"

# -----------------------------------------------------------------------------
# 2. Pull the baseline model everyone in the cohort uses
# -----------------------------------------------------------------------------
hr
echo "STEP 2 — Pull the REQUIRED baseline model: llama3.2:3b"
hr
echo "This is the model MAKE 2 is built around. Small (~2 GB), runs on almost"
echo "any laptop including CPU-only. The whole cohort measures this same model"
echo "so everyone's numbers are comparable."
echo
echo "\$ ollama pull llama3.2:3b"
ollama pull llama3.2:3b
echo
echo "A 'pull' downloads the model once and caches it. Pull it again later and"
echo "Ollama just verifies the cache — no re-download."
pause "Next: inspect what you just pulled"

# -----------------------------------------------------------------------------
# 3. Inspect a model
# -----------------------------------------------------------------------------
hr
echo "STEP 3 — Look at the model's details."
hr
echo "\$ ollama show llama3.2:3b"
ollama show llama3.2:3b
echo
echo "Things worth noticing:"
echo "  * parameters   — the '3B' — how big the model is"
echo "  * context length — how much text it can consider at once"
echo "  * quantization — how the weights are compressed to fit in memory"
echo "                   (e.g. Q4 = 4-bit; smaller = less RAM, slightly less"
echo "                    accurate — a tradeoff you'll feel in MAKE 2)"
pause "Next: talk to the model by hand for a moment"

# -----------------------------------------------------------------------------
# 4. Run it interactively (the human-eyeball test)
# -----------------------------------------------------------------------------
hr
echo "STEP 4 — Chat with the model directly."
hr
echo "This opens an interactive session. Try asking it:"
echo
echo "    Return a JSON object with keys 'name' and 'age' for a person named Sam who is 40."
echo
echo "Watch whether it returns CLEAN json, or wraps it in \`\`\`json fences, or adds"
echo "chatter like 'Sure! Here is the JSON:'. That mess is exactly what MAKE 2 is about."
echo
echo "Type /bye to leave the chat and come back to this script."
pause "Launch the interactive session now"
ollama run llama3.2:3b
echo
echo "Back from the chat session."
pause "Next: see what's currently loaded in memory"

# -----------------------------------------------------------------------------
# 5. What's loaded right now?
# -----------------------------------------------------------------------------
hr
echo "STEP 5 — See which models are loaded into RAM/VRAM right now."
hr
echo "\$ ollama ps"
ollama ps
echo
echo "'list' = what's on disk.  'ps' = what's loaded in memory this second."
echo "Ollama loads a model on first use and unloads it after a few idle minutes."
echo "The first call in MAKE 2 will be slower because the model has to load — an"
echo "effect you'll want to account for when you measure latency."
pause "Next (OPTIONAL): pull a larger model if your hardware can handle it"

# -----------------------------------------------------------------------------
# 6. OPTIONAL — pull a bigger model for the MAKE 2 comparison
# -----------------------------------------------------------------------------
hr
echo "STEP 6 (OPTIONAL) — Pull a larger model for the optional comparison."
hr
echo "MAKE 2 lets you ALSO test a bigger local model if your machine has the"
echo "memory. This is optional. If you're on a small laptop, skip it — the"
echo "baseline is all you need to complete the assignment."
echo
echo "Rough memory guidance:"
echo "    llama3.1:8b    needs ~8 GB    (16 GB machine)"
echo "    qwen2.5:7b     needs ~7 GB    (strong at structured output)"
echo "    mistral:7b     needs ~7 GB    (a different model family)"
echo
read -r -p "Pull a larger model now? Type the exact name, or press Enter to skip: " BIGMODEL
if [ -n "${BIGMODEL}" ]; then
  echo "\$ ollama pull ${BIGMODEL}"
  ollama pull "${BIGMODEL}"
  echo "Done. In MAKE 2 you can set this as your optional second model."
else
  echo "Skipped. The baseline llama3.2:3b is enough for MAKE 2."
fi
pause "Next: how to reclaim disk space when you're done"

# -----------------------------------------------------------------------------
# 7. Cleanup (how to get your disk back)
# -----------------------------------------------------------------------------
hr
echo "STEP 7 — Removing models to reclaim disk."
hr
echo "Models stay on disk until you remove them. To delete one:"
echo
echo "    ollama rm <model-name>"
echo
echo "DO NOT remove llama3.2:3b — you need it for MAKE 2. But if you pulled a"
echo "big model just to try it and want the space back, this is how."
echo
echo "Current disk usage:"
ollama list
echo
echo "This lesson does not delete anything for you. Cleanup is your call."

# -----------------------------------------------------------------------------
# Done
# -----------------------------------------------------------------------------
hr
echo "LESSON COMPLETE."
hr
echo "You now know how to: install, pull, inspect, run, monitor, and remove"
echo "local models with Ollama."
echo
echo "You have llama3.2:3b downloaded and working. That is everything MAKE 2"
echo "assumes. Open the MAKE 2 README when you're ready."
