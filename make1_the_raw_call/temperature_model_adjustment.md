| File | Line | Code | Comment |
|---|---|---|---|
| `pyproject.toml` | 14–15 | `# <1.0: anthropic 1.x and 2.x removed the 'temperature' argument from` | Explains why the anthropic version is capped. |
| `pyproject.toml` | 16 | `"anthropic>=0.40,<1.0",` | Caps anthropic below 1.0, where `temperature` still works. This is the functional change. |
| `uv.lock` | `anthropic` entry | `version = "0.125.0"` (was 2.25.0) | Lock file re-resolved to the capped version. Not hand-edited. |
| `make1_the_raw_call/run_experiment.py` | 52 | `# CHANGED FOR MAKE 1: temperature is only accepted by these two models in this` | Marks the model list as temperature-limited. |
| `make1_the_raw_call/run_experiment.py` | 56–57 | `"haiku": "claude-haiku-4-5-20251001",  # temperature OK` (and sonnet) | Notes which models accept temperature. |
| `make1_the_raw_call/run_experiment.py` | 58–60 | `# "opus": "claude-opus-5-6",  # CHANGED FOR MAKE 1: rejects temperature, not used` (plus `sonnet5`, `haiku5`) | Newer models kept commented out, since they reject temperature. |
| `make1_the_raw_call/run_experiment.py` | 134–135 | `# CHANGED FOR MAKE 1: temperature is passed so the matrix really varies it.` | Explains why temperature is passed and which SDK version it needs. |
| `make1_the_raw_call/run_experiment.py` | 142 | `temperature=temperature,` | Unchanged code. Listed because it's the line the comment above describes. |
