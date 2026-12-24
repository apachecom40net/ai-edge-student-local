#!/usr/bin/env python
"""
check_make.py -- run this BEFORE you push. It is the same check the feedback
program runs, so there are no surprises later.

    python check_make.py 1

It answers three questions, in order, because they fail in that order:

    1. Are the artifacts there?      log.jsonl, a chart, FINDINGS.md
    2. Is the log well-formed?       required fields, right types
    3. Did you actually run it?      enough rows, and did anything VARY

Number three is the one people skip. A log can be perfectly typed and still be
worthless -- twenty-four records at a single temperature satisfy every schema
rule and answer no question at all. Coverage is not bureaucracy. It is the
difference between data and a pile of records.

This makes NO API call and costs nothing. Run it as often as you like.
"""

import sys
from pathlib import Path

try:
    # COVERAGE and LogWriter are unused here on purpose: importing them proves aiedge loads.
    from aiedge import COVERAGE, SPECS, LogWriter, validate_make  # noqa: F401
except ImportError:
    sys.exit(
        "Cannot import aiedge.\n"
        "  From the repo root:  python -m pip install -e .\n"
        "  If that does not fix it, go run make0_the_gate/check_setup.py --\n"
        "  this is a MAKE 0 problem and it will follow you all seven MAKEs."
    )

MAKE_DIRS = {
    0: "make0_the_gate",
    1: "make1_the_raw_call",
    2: "make2_local_structured",
    3: "make3_chaining",
    4: "make4_tools_and_mcp",
    5: "make5_guardrails_and_security",
    6: "make6_rag_krag_memory",
    7: "make7_orchestration_reflection",
    8: "make8_evaluation",
    9: "make9_capstone",
}

CHART_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg", ".pdf"}

ok = True


def check(label: str, passed: bool, fix: str = "", fail_label: str = "") -> None:
    global ok
    if passed:
        print(f"  [PASS]  {label}")
        return
    ok = False
    print(f"  [FAIL]  {fail_label or label}")
    if fix:
        print(f"          -> {fix}")


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        print(__doc__)
        print("Usage:  python check_make.py <n>     e.g.  python check_make.py 1")
        return 2

    n = int(sys.argv[1])
    if n not in SPECS:
        print(f"No such MAKE: {n}. Valid: {sorted(SPECS)}")
        return 2

    # Anchor off THIS file, not the working directory. Students run scripts from
    # wherever they happen to be standing, and a relative path that assumes
    # otherwise is a bug waiting for a Tuesday.
    repo_root = Path(__file__).resolve().parent
    make_dir = repo_root / MAKE_DIRS[n]

    print(f"\n--- MAKE {n}: pre-push check ---\n")

    if not make_dir.exists():
        print(f"  [FAIL]  {MAKE_DIRS[n]}/ does not exist.")
        print(f"          Expected it at: {make_dir}")
        return 1

    # ---- 1. the three artifacts ----
    #
    # Every MAKE produces the same three things: the measured log, a chart, and a
    # written finding. Not because we like symmetry, but because a number with no
    # picture is unreadable, and a picture with no sentence under it is a
    # decoration. The three together are an argument.
    log_path = make_dir / "log.jsonl"
    check(
        "log.jsonl exists",
        log_path.exists(),
        f"run the experiment. Expected at: {log_path}",
        fail_label="log.jsonl is MISSING -- the experiment never ran",
    )

    charts = [p for p in make_dir.iterdir() if p.suffix.lower() in CHART_SUFFIXES and p.is_file()]
    check(
        f"a chart exists ({', '.join(p.name for p in charts) if charts else 'none'})",
        bool(charts),
        "run visualize.py -- and then improve it. The stub is deliberately weak.",
        fail_label="no chart found (.png/.svg/.pdf) -- the numbers are unreadable",
    )

    findings = make_dir / "FINDINGS.md"
    findings_written = False
    why_not = ""
    if findings.exists():
        text = findings.read_text(encoding="utf-8", errors="replace")

        # Counting words does not work here: the template is full of prose (its
        # own instructions), so an untouched template sails past any word-count
        # bar. What distinguishes a written FINDINGS is that the PROMPTS got
        # answered.
        #
        # The template asks questions in blockquotes ('>'). An empty '>' is an
        # unanswered question. A '>' with a sentence after it is an answer.
        #
        # Judge PROPORTIONALLY, not absolutely. Demanding every last blank be
        # filled turns a helpful check into a nag, and a nag gets ignored -- which
        # costs more than the blank it was policing. Most of the questions
        # answered, and the headline numbers filled in, is the real bar.
        lines = text.splitlines()
        unanswered = sum(1 for ln in lines if ln.strip() == ">")
        answered = sum(1 for ln in lines if ln.strip().startswith(">") and len(ln.strip()) > 20)
        prompts = unanswered + answered

        # '___' is our placeholder for a number they were asked to compute.
        # Leaving those in means the arithmetic never happened.
        placeholders = text.count("___")

        if prompts == 0:
            # No template structure -- they wrote it freehand. Fine. Just check
            # that something substantial is there.
            findings_written = len(text.split()) >= 120
            if not findings_written:
                why_not = "there is almost nothing written here"
        else:
            enough_answered = answered >= max(2, (prompts + 1) // 2)
            findings_written = enough_answered and placeholders == 0
            if not enough_answered:
                why_not = (
                    f"only {answered} of {prompts} questions answered "
                    "-- the '>' prompts are where you say what you saw"
                )
            elif placeholders:
                why_not = (
                    f"{placeholders} '___' placeholder(s) left -- those are "
                    "numbers you were asked to work out from your own log"
                )

    check(
        "FINDINGS.md has been written",
        findings_written,
        (f"{why_not}.\n          " if why_not else "")
        + "The template is not the finding. This is the part that goes on your\n"
        "          resume -- not the code.",
        fail_label="FINDINGS.md is missing or still just the template",
    )

    if not log_path.exists():
        print("\n  Nothing else can be checked without a log. Run the experiment.\n")
        return 1

    # ---- 2 + 3. schema, then coverage ----
    print()
    schema_ok = validate_make(n, path=log_path)
    if not schema_ok:
        globals()["ok"] = False

    # ---- verdict ----
    if ok and schema_ok:
        print("  Ready to push.\n")
        print("    git add .")
        print(f'    git commit -m "MAKE {n}"')
        print("    git push\n")
        print("  Run `git status` first. Every time. .env must not be on that list.\n")
        return 0

    print("  Fix the above before pushing.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
