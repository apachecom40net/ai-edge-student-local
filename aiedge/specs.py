"""
aiedge.specs -- what each MAKE must put in `extra`, and a validator so you can
check your own log BEFORE you push.

We name the fields and the types. YOU write the code that extracts them.

Naming was never the hard part. Counting tool_def_tokens is the hard part.
Building ground truth so that tool_correct means something is the hard part.
Standardization is the price of shared analysis -- if your field is called
`temp` and mine is called `temperature`, no one can pool our data.

    from aiedge import show_spec, validate_make

    show_spec(1)        # what does MAKE 1 require?
    validate_make(1)    # is my log.jsonl actually compliant?
"""

from pathlib import Path
from typing import Any, Dict

from .writer import LogWriter

# For each MAKE: required `extra` field -> expected python type.
SPECS: Dict[int, Dict[str, type]] = {
    0: {},  # the gate. one call. prove the four pillars work.
    1: {
        "temperature": float,
        "sys_id": str,
        "model_tier": str,
        "context_padding_tokens": int,
    },
    # MAKE 2 (Local LLMs; structured output) -- three tiers of enforcement.
    2: {
        "tier": str,             # prompted | json_mode | constrained
        "model_name": str,       # e.g. llama3.2:3b
        "email_id": str,         # which corpus email, e.g. "e04"
        "parse_ok": bool,        # mechanical: did valid JSON come back?
        "schema_valid": bool,    # did it satisfy the Pydantic schema (enum incl.)?
        "field_accuracy": float, # 0.0-1.0 vs the answer key
        "retry_count": int,      # cleanup attempts the parser needed
    },
    # MAKE 3 (Chaining) -- being designed.
    3: {},
    # MAKE 4 (Tools & MCP) -- carried forward from the old MAKE 3.
    4: {
        "n_tools": int,
        "tool_called": str,
        "tool_correct": bool,
        "tool_def_tokens": int,  # the tool-definition token tax
        "via_mcp": bool,
    },
    # MAKE 5 (Guardrails & security) -- carried forward from the old MAKE 4.
    5: {
        "input_class": str,      # benign | injected
        "gate1_reject": bool,
        "gate2_reject": bool,
        "leaked": bool,
        "hil_mode": str,         # none | review | approve
        "legs_present": int,     # how many legs of the trifecta are live: 0-3
        "mitigation": str,
        "exploit_fires": bool,   # THE metric. true on baseline, false after.
    },
    # MAKE 6 (RAG, KRAG -- memory & context) -- being designed.
    6: {},
    # MAKE 7 (Multi-agent orchestration; reflection) -- carried forward from old MAKE 5.
    7: {
        "topology": str,         # single | supervisor | blackboard
        "agent_role": str,
        "n_agents": int,
        "parallel": bool,
        "handoffs": int,
    },
    # MAKE 8 (Evaluation & benchmarking) -- carried forward from old MAKE 6.
    8: {
        "eval_name": str,
        "judge_model": str,
        "judge_score": float,
        "human_score": float,
        "regression_flag": bool,
    },
    9: {},  # capstone. freedom, earned. You design your own measurements.
}

# correctness="unk" is legal only through MAKE 1.
UNK_ALLOWED_THROUGH = 1


# --- COVERAGE ----------------------------------------------------------------
# "Is each record well-formed?" (SPECS) is necessary but not sufficient. A log
# can be schema-perfect and still not be an experiment -- e.g. every row at one
# temperature. COVERAGE asks the second question: did you run enough, and did the
# thing you were supposed to vary actually vary?
#
# Placeholder modules have empty coverage until their content is designed.
COVERAGE: Dict[int, Dict[str, object]] = {
    0: {"min_rows": 1, "vary": []},
    1: {"min_rows": 24,
        "vary": ["temperature", "sys_id", "model_tier", "context_padding_tokens"]},
    2: {"min_rows": 60, "vary": ["tier"]},   # 3 tiers x 20 emails (>=1 repeat)
    3: {"min_rows": 0, "vary": []},   # designing (chaining)
    4: {"min_rows": 20, "vary": ["n_tools"]},
    5: {"min_rows": 20, "vary": ["input_class", "mitigation", "exploit_fires"]},
    6: {"min_rows": 0, "vary": []},   # designing (RAG/KRAG/memory)
    7: {"min_rows": 20, "vary": ["topology"]},
    8: {"min_rows": 20, "vary": ["eval_name"]},
    9: {"min_rows": 0, "vary": []},   # capstone: you define your own
}


def show_spec(n: int) -> None:
    """Print what MAKE n requires in `extra`."""
    if n not in SPECS:
        raise KeyError(f"No such MAKE: {n}. Valid: {sorted(SPECS)}")
    spec = SPECS[n]
    print(f"\n--- MAKE {n}: required `extra` fields ---")
    if not spec:
        print("  (none -- this MAKE does not constrain `extra`)")
    else:
        width = max(len(k) for k in spec)
        for field, typ in spec.items():
            print(f"  {field:<{width}}  {typ.__name__}")
    unk = "allowed" if n <= UNK_ALLOWED_THROUGH else 'NOT allowed -- use "pass" or "fail"'
    print(f'\n  correctness="unk": {unk}\n')


def validate_make(n: int, path: "str | Path" = "log.jsonl") -> bool:
    """Check log.jsonl against the MAKE n spec. Run this BEFORE you push.

    Returns True if clean. Prints every problem it finds -- it does not stop at
    the first one, because you would rather fix five things once than once five
    times.
    """
    if n not in SPECS:
        raise KeyError(f"No such MAKE: {n}. Valid: {sorted(SPECS)}")

    p = Path(path)
    if not p.exists():
        print(f"FAIL: {path} does not exist. Did you run the experiment?")
        return False

    rows = LogWriter.read(assignment=f"a{n}", path=path)
    if not rows:
        print(f'FAIL: no rows with assignment="a{n}" in {path}.')
        print(f'      Did you construct LogWriter(assignment="a{n}")?')
        return False

    spec = SPECS[n]
    problems = []

    for i, row in enumerate(rows):
        extra = row.get("extra", {})

        for field, typ in spec.items():
            if field not in extra:
                problems.append(f"row {i}: missing extra['{field}']")
                continue
            val = extra[field]
            # bool is a subclass of int in python -- do not let that slide.
            if typ is int and isinstance(val, bool):
                problems.append(f"row {i}: extra['{field}'] is bool, expected int")
            elif typ is float and isinstance(val, int) and not isinstance(val, bool):
                pass  # an int where a float is wanted is fine
            elif not isinstance(val, typ):
                problems.append(
                    f"row {i}: extra['{field}'] is {type(val).__name__}, "
                    f"expected {typ.__name__}"
                )

        if n > UNK_ALLOWED_THROUGH and row.get("correctness") == "unk":
            problems.append(
                f'row {i}: correctness="unk" is not allowed after MAKE '
                f"{UNK_ALLOWED_THROUGH}. Decide: pass or fail."
            )

    if problems:
        print(f"\nvalidate_make({n}): {len(problems)} problem(s) in {len(rows)} row(s)\n")
        for prob in problems[:25]:
            print(f"  {prob}")
        if len(problems) > 25:
            print(f"  ... and {len(problems) - 25} more")
        print()
        return False

    # ---- schema clean. now: did you actually RUN the experiment? ----
    # Warnings, not failures -- you may be mid-run. But if you are about to push,
    # a log that passes schema and fails coverage is one you cannot draw a
    # conclusion from, and the conclusion is the deliverable.
    cov = COVERAGE.get(n, {})
    warnings = []

    min_rows = cov.get("min_rows", 0)
    if len(rows) < min_rows:
        warnings.append(
            f"only {len(rows)} rows -- MAKE {n} expects at least {min_rows}. "
            "Did the full experiment run?"
        )
    for field in cov.get("vary", []):
        seen = {repr(r.get("extra", {}).get(field))
                for r in rows if field in r.get("extra", {})}
        if len(seen) <= 1:
            only = next(iter(seen)) if seen else "nothing"
            warnings.append(
                f"extra['{field}'] never varies -- every row has {only}. "
                f"You measured one value of {field}, {len(rows)} times."
            )

    print(f"\nvalidate_make({n}): schema OK -- {len(rows)} rows, all compliant.")
    if warnings:
        print(f"\n  But {len(warnings)} coverage warning(s):\n")
        for w in warnings:
            print(f"  [!] {w}")
        print("\n  The schema is fine. The EXPERIMENT may not be. Read the README.\n")
        return True
    print("  Coverage OK too. Push it.\n")
    return True
