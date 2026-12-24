"""
MAKE 2 -- STRUCTURED OUTPUT, MEASURED LOCALLY

No cloud. No bill. A small model on YOUR machine (via Ollama) extracts structured
data from messy support emails -- at THREE tiers of output enforcement -- and you
measure how reliable, how fast, and (in tokens/seconds, not dollars) how expensive
each tier is.

    Tier 1  "prompted"     Ask for JSON in the prompt; parse it yourself.
                           The model is free to wrap it in chatter and fences.
    Tier 2  "json_mode"    format="json": syntactically valid JSON is guaranteed.
                           The SHAPE still is not.
    Tier 3  "constrained"  format=<the JSON Schema your Pydantic model emits>:
                           generation is constrained to your schema's grammar.
                           Valid shape guaranteed; only CONTENT can still be wrong.

Run it:

    python run_experiment.py

...and it will immediately fail, because measure() is not written. That is the
assignment. Scroll down.

PREREQUISITE: complete PREREQ_ollama.md first. This script assumes Ollama is
installed, `llama3.2:3b` is pulled, and `pip install ollama` is done in your venv.
"""

import json
import time
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field

import ollama

from aiedge import LogWriter, here, validate_make

ASSIGNMENT = "a2"

# Anchor the log and corpus to THIS directory, not to wherever the shell is.
HERE = here(__file__)
LOG_PATH = HERE / "log.jsonl"
CORPUS_DIR = HERE / "corpus"

# ---------------------------------------------------------------------------
# CONFIG -- you may change these.
# ---------------------------------------------------------------------------
BASELINE_MODEL = "llama3.2:3b"   # REQUIRED baseline -- the whole cohort runs this
OPTIONAL_MODEL = None            # e.g. "llama3.1:8b" IF your hardware can run it;
                                 # leave None to skip the comparison.
REPEATS = 5                      # runs per email per tier -> variance, not a point

# ---------------------------------------------------------------------------
# THE SHARED SCHEMA -- do not modify. The whole cohort uses this exact shape so
# results are comparable. (name and age are Optional: a correct null is a legal
# answer for emails that state no name / no age.)
# ---------------------------------------------------------------------------
class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SupportTicket(BaseModel):
    name: Optional[str] = Field(None, description="The writer's name, or null if not stated")
    age: Optional[int] = Field(None, description="The writer's age as an integer, or null if not stated")
    priority: Priority = Field(..., description="Severity: low, medium, high, or critical")
    issues: List[str] = Field(default_factory=list, description="Specific product bugs mentioned")


# The three tiers, as (tier_name, format_argument_for_ollama).
#   Tier 1: no constraint      -> format=""      (you clean up the mess)
#   Tier 2: syntactic JSON     -> format="json"
#   Tier 3: schema-constrained -> format=<schema dict>
TIERS = [
    ("prompted", ""),
    ("json_mode", "json"),
    ("constrained", SupportTicket.model_json_schema()),
]

SYSTEM_PROMPT = (
    "You extract structured support-ticket data from a user email. "
    "Return the user's name, age, a priority of low/medium/high/critical, "
    "and a list of specific product issues. If the name or age is not stated, "
    "use null. Return ONLY a JSON object, no commentary."
)


# ===========================================================================
#  >>>>>>>>>>>>>>>>>>>>>>>>>  YOUR JOB -- the assignment  <<<<<<<<<<<<<<<<<<<<<
# ===========================================================================
def measure(model: str, fmt, email_text: str) -> dict:
    """Make ONE local extraction. Time it. Read what it cost. Return the facts.

    Same shape of job as MAKE 1's measure(): you make the call, you time it, you
    read the usage, and you RETURN A DICT. The harness below does the logging and
    the grading -- you just report what happened on the call. About fifteen lines.

    Steps:

      1. Build the messages: a system message (SYSTEM_PROMPT) and a user message
         holding `email_text`.

      2. Time the call:
             t0 = time.perf_counter()
             resp = ollama.chat(model=model, messages=messages, format=fmt)
             elapsed = time.perf_counter() - t0
         Notes:
           - For TIER 1, `fmt` is "" (empty string). Pass format="" -- Ollama
             treats empty as "no constraint", so the model is free to misbehave.
             That freedom is the point; do not "fix" it.
           - The raw text is resp["message"]["content"].
           - Ollama returns usage fields on `resp`:
                 resp.get("prompt_eval_count")  -> input tokens
                 resp.get("eval_count")         -> output tokens
                 resp.get("total_duration")     -> nanoseconds (server-side)
             Use .get() -- fields can be missing if a call errors.

      3. Return a dict with these EXACT keys (the harness reads them):
             {
               "raw_text":      resp["message"]["content"],
               "input_tokens":  resp.get("prompt_eval_count") or 0,
               "output_tokens": resp.get("eval_count") or 0,
               "latency_s":     elapsed,
             }

    Wrap the call in try/except if you like -- but a tier-1 PARSE failure is NOT
    an exception; it is a normal, expected result the harness records downstream.
    Only a genuine call error (model not pulled, Ollama not running) should raise.
    """
    raise NotImplementedError(
        "measure() is the assignment. Call the local model at the given tier, "
        "time it, read the usage fields, and RETURN THE DICT described above. "
        "About fifteen lines."
    )
# ===========================================================================
#  END OF YOUR ASSIGNMENT. Everything below is provided -- read it; you will
#  imitate this harness in later MAKEs.
# ===========================================================================


# ---------------------------------------------------------------------------
# PROVIDED: tolerant parser for Tier 1 (works for all tiers).
# Returns (dict|None, parse_ok, retry_count).
# ---------------------------------------------------------------------------
def clean_and_parse(content: str):
    if content is None:
        return None, False, 0

    attempts = 0

    def try_load(s):
        try:
            return json.loads(s)
        except Exception:
            return None

    obj = try_load(content)                      # attempt 0: raw
    if obj is not None:
        return obj, True, attempts

    attempts += 1                                # attempt 1: strip ```json fences
    stripped = content.strip()
    if stripped.startswith("```"):
        parts = stripped.split("```")
        if len(parts) >= 2:
            stripped = parts[1]
            if stripped.lstrip().lower().startswith("json"):
                stripped = stripped.lstrip()[4:]
    obj = try_load(stripped)
    if obj is not None:
        return obj, True, attempts

    attempts += 1                                # attempt 2: outermost braces + repair
    start, end = content.find("{"), content.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = content[start:end + 1]
        candidate = candidate.replace(",\n}", "\n}").replace(",}", "}").replace(",]", "]")
        obj = try_load(candidate)
        if obj is not None:
            return obj, True, attempts

    return None, False, attempts


# ---------------------------------------------------------------------------
# PROVIDED: grading against the shared answer key.
# ---------------------------------------------------------------------------
_ANSWER_KEY = None


def _load_key():
    global _ANSWER_KEY
    if _ANSWER_KEY is None:
        with (CORPUS_DIR / "answer_key.json").open(encoding="utf-8") as f:
            _ANSWER_KEY = json.load(f)
    return _ANSWER_KEY


def _norm_name(n):
    return (n or "").strip().lower() if n is not None else None


def score_issues(extracted: list, expected_keywords: list) -> float:
    """Fraction of EXPECTED issues 'covered' by some extracted issue (keyword
    substring match), lightly penalized for gross over-generation."""
    if not expected_keywords:
        return 1.0 if len(extracted) == 0 else 0.0
    ex_lower = [str(x).lower() for x in extracted]
    covered = 0
    for kw_group in expected_keywords:
        if any(any(kw in e for kw in kw_group) for e in ex_lower):
            covered += 1
    recall = covered / len(expected_keywords)
    precision = min(1.0, len(expected_keywords) / len(extracted)) if extracted else 0.0
    if recall == 0:
        return 0.0
    return round(0.75 * recall + 0.25 * precision, 3)


def grade(email_id: str, parsed):
    """Returns (schema_valid: bool, field_accuracy: float in [0,1])."""
    key = _load_key()[email_id]
    if parsed is None:
        return False, 0.0

    schema_valid = True
    try:
        SupportTicket(**parsed)
    except Exception:
        schema_valid = False

    name_score = 1.0 if _norm_name(parsed.get("name")) == _norm_name(key["name"]) else 0.0
    age_score = 1.0 if parsed.get("age") == key["age"] else 0.0
    pri_score = 1.0 if str(parsed.get("priority", "")).lower() == key["priority"] else 0.0
    got_issues = parsed.get("issues", []) or []
    if not isinstance(got_issues, list):
        got_issues = [str(got_issues)]
    issue_score = score_issues(got_issues, key["issues_keywords"])

    field_accuracy = round((name_score + age_score + pri_score + issue_score) / 4.0, 3)
    return schema_valid, field_accuracy


# ---------------------------------------------------------------------------
# PROVIDED: corpus loader and the driving harness.
# ---------------------------------------------------------------------------
def load_corpus():
    emails = []
    with (CORPUS_DIR / "emails.jsonl").open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                emails.append(json.loads(line))
    return emails


def main() -> None:
    if not (CORPUS_DIR / "emails.jsonl").exists():
        raise SystemExit("corpus/emails.jsonl not found. Re-clone your repo.")

    emails = load_corpus()
    models = [BASELINE_MODEL] + ([OPTIONAL_MODEL] if OPTIONAL_MODEL else [])
    log = LogWriter(assignment=ASSIGNMENT, path=LOG_PATH)

    total = len(models) * len(TIERS) * len(emails) * REPEATS
    print(f"Running {total} extractions "
          f"({len(models)} model(s) x {len(TIERS)} tiers x {len(emails)} emails "
          f"x {REPEATS} repeats)")
    print("Local model -- this costs time, not money. The first call per model is "
          "slower (model load); note that when you read latency.")

    done = 0
    for model in models:
        for tier_name, fmt in TIERS:
            for email in emails:
                for _ in range(REPEATS):
                    m = measure(model, fmt, email["text"])

                    parsed, parse_ok, retry_count = clean_and_parse(m["raw_text"])
                    schema_valid, field_accuracy = grade(email["id"], parsed)
                    correctness = "pass" if (schema_valid and field_accuracy == 1.0) else "fail"

                    log.write(
                        model=model,
                        input_tokens=int(m["input_tokens"]),
                        output_tokens=int(m["output_tokens"]),
                        latency_s=float(m["latency_s"]),
                        cost_usd=0.0,             # LOCAL model: no dollar cost, and
                                                  # it is not in the PRICES table, so
                                                  # we MUST pass cost_usd explicitly.
                        correctness=correctness,  # REAL now -- no more "unk".
                        params={"tier": tier_name, "format": "schema" if isinstance(fmt, dict) else (fmt or "none")},
                        extra={
                            "tier": tier_name,
                            "model_name": model,
                            "email_id": email["id"],
                            "parse_ok": parse_ok,
                            "schema_valid": schema_valid,
                            "field_accuracy": float(field_accuracy),
                            "retry_count": int(retry_count),
                        },
                        output_preview=m["raw_text"],
                    )
                    done += 1
                    if done % 25 == 0:
                        print(f"  {done}/{total}")

    log.summary()
    validate_make(2, path=LOG_PATH)
    print("\nNow: python visualize.py   (then make it say something)")


if __name__ == "__main__":
    main()
