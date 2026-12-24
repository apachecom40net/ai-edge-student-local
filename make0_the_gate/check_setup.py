"""
MAKE 0 -- THE GATE

Four pillars. If any one of them is broken, everything downstream breaks in a
way that looks like a different problem. So we check them here, in week one,
instead of in week seven.

    python check_setup.py

Checks: venv active, aiedge installed FROM THIS REPO, .env key present,
LogWriter writes, git.
Makes NO API call and costs nothing. See hello_call.py for the real call.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ok = True

# Where is this repo? Everything below is relative to it: .env lives here, the
# aiedge package lives here, and git runs here. Anchor it ONCE, off this file's
# own location -- not off the current working directory, which depends on where
# the student happened to be standing when they typed the command.
REPO_ROOT = Path(__file__).resolve().parents[1]


def check(label: str, passed: bool, fix: str = "", fail_label: str = "") -> None:
    """Print one gate line.

    `label` is phrased as the thing that SHOULD be true, which reads correctly on
    a PASS. On a FAIL that same phrasing goes strange -- "[FAIL] .env exists"
    parses as "it failed at existing," which is not what anyone needs to read
    while debugging. So a check may supply `fail_label`: the phrasing to use when
    the answer is no.
    """
    global ok
    if passed:
        print(f"  [PASS]  {label}")
        return
    ok = False
    print(f"  [FAIL]  {fail_label or label}")
    if fix:
        print(f"          -> {fix}")


print("\n--- MAKE 0: the four pillars ---\n")

# 1. venv
# The activate command differs by shell, so name the right one rather than making
# the student translate. Windows users will otherwise paste the bash line, get
# nothing, and reasonably conclude the instructions are wrong.
IS_WINDOWS = os.name == "nt"
ACTIVATE = (
    r".venv\Scripts\Activate.ps1   (PowerShell)"
    "\n                     .venv\\Scripts\\activate.bat   (cmd.exe)"
    if IS_WINDOWS
    else "source .venv/bin/activate"
)

in_venv = sys.prefix != sys.base_prefix
check(
    "virtual environment is active",
    in_venv,
    f"python -m venv .venv   then:  {ACTIVATE}",
    fail_label="virtual environment is NOT active",
)

# 2. the DEPENDENCIES of aiedge.
#    Check these BEFORE aiedge itself. If you skip the install, `import aiedge`
#    can still appear to work -- python puts the current directory on sys.path,
#    so standing in the repo root is enough to find the aiedge/ FOLDER. It only
#    blows up when that folder tries to import pydantic, which was never
#    installed. Confusing symptom, simple cause: you did not install.
missing = []
for mod in ("pydantic", "anthropic", "dotenv", "matplotlib"):
    try:
        __import__(mod)
    except ImportError:
        missing.append(mod)
check(
    "dependencies are installed",
    not missing,
    f"missing: {', '.join(missing)}.  Run from the repo root: python -m pip install -e ."
    if missing
    else "",
)

# 3. aiedge itself -- and is it INSTALLED, or are we just standing next to it?
try:
    import aiedge
    from aiedge import LogWriter

    has_pkg = True
except ImportError:
    has_pkg = False
check(
    "aiedge is importable",
    has_pkg,
    "from the repo root (where pyproject.toml is): python -m pip install -e .",
    fail_label="aiedge is NOT importable",
)

if has_pkg:
    # An editable install leaves a dist-info record. A bare folder on sys.path
    # does not. This distinction matters: `cd make1_the_raw_call` and the folder
    # trick stops working, and you get a ModuleNotFoundError that looks like a
    # brand new problem but is the same old one.
    try:
        from importlib.metadata import version

        version("aiedge")
        installed = True
    except Exception:
        installed = False
    check(
        "aiedge is INSTALLED (not just a folder on sys.path)",
        installed,
        "python -m pip install -e .   -- otherwise it only imports from the "
        "repo root, and breaks the moment you cd into a MAKE directory",
    )

    # 3c. WHICH aiedge did we just import?
    #
    # The two checks above can BOTH pass while you are running someone else's
    # code. "Importable" and "has install metadata" are not the same question as
    # "is this the code in front of me."
    #
    # An old `pip install .` (no -e) COPIES the package into site-packages.
    # That copy does not track the repo. Edit a file here, and the copy does not
    # change -- so your edits appear to do nothing, which is a maddening way to
    # lose an afternoon. Worse, if that copy is stale or half-written, pip will
    # cheerfully report the package as installed while the import fails.
    #
    # An editable install (-e) does the opposite: it points BACK at this repo, so
    # aiedge.__file__ lands inside the repo. That is what we want, and it is the
    # only way the package you are learning from is the package you can read.
    #
    # So: ask where the import actually came from.
    pkg_path = Path(aiedge.__file__).resolve()
    from_repo = REPO_ROOT in pkg_path.parents
    in_site_packages = "site-packages" in pkg_path.parts

    check(
        "aiedge is the copy IN THIS REPO (not a stale install elsewhere)",
        from_repo and not in_site_packages,
        f"you are importing aiedge from:\n"
        f"            {pkg_path}\n"
        f"          but this repo is at:\n"
        f"            {REPO_ROOT}\n"
        "          That is a COPY, made by an old `pip install .` (no -e).\n"
        "          Your edits to this repo will not affect it. Replace it:\n"
        "              python -m pip uninstall -y aiedge\n"
        "              python -m pip install -e .    (from the repo root)",
        fail_label="aiedge is being imported from SOMEWHERE ELSE, not this repo",
    )

# 4. THE API KEY -- four separate questions, not one.
#
# The naive check is `os.environ.get("ANTHROPIC_API_KEY")` -- and it is wrong,
# because it passes when the key is set MACHINE-WIDE (a leftover from Claude
# Code, another project, a shell profile). The student never makes a .env, never
# learns where it goes, never confirms it is gitignored -- and then it breaks on
# a different machine in week five and they have no idea why.
#
# Worse: a student who thinks they have a working .env but does not is one
# careless `git add` away from committing a live key later.
#
# So we check the FILE, not just the variable.

ENV_FILE = REPO_ROOT / ".env"

# 4a. does the file exist, in the right place?
check(
    ".env exists in the repo root",
    ENV_FILE.exists(),
    f"create it at:  {ENV_FILE}\n"
    "          with one line:  ANTHROPIC_API_KEY=sk-ant-...\n"
    "          (copy .env.example -- it is already there as a starting point)",
    fail_label="there is NO .env in the repo root",
)

# 4b. is git actually ignoring it?  <-- the check that really matters
#     If this fails, you are one `git add -A` away from publishing a live key.
if ENV_FILE.exists() and shutil.which("git"):
    ignored = (
        subprocess.run(
            ["git", "check-ignore", "-q", str(ENV_FILE)],
            cwd=REPO_ROOT,
            capture_output=True,
        ).returncode
        == 0
    )
    check(
        ".env is gitignored (your key cannot be committed)",
        ignored,
        "STOP. .gitignore is not excluding .env. Add a line containing\n"
        "          .env\n"
        "          to .gitignore BEFORE you run `git add`. A key pushed to a\n"
        "          public repo is scraped by bots within minutes.",
        fail_label=".env is NOT gitignored -- your key CAN be committed",
    )
else:
    check(
        ".env is gitignored (your key cannot be committed)",
        False,
        "cannot verify -- create .env first",
        fail_label="cannot check whether .env is gitignored (no .env yet)",
    )

# 4c. is a key actually IN THE FILE?
#
# This is subtler than it looks, and the naive version has a real bug in it.
#
# The obvious approach is: load_dotenv(ENV_FILE), then read os.environ. But
# load_dotenv on a file that DOES NOT EXIST is a no-op -- it does not raise, it
# does not warn, it just quietly does nothing. So os.environ still holds whatever
# was already there. And if you have a machine-wide ANTHROPIC_API_KEY (a leftover
# from Claude Code, another project, a shell profile), you now read THAT, and the
# check passes -- on a machine with no .env at all.
#
# That is not a hypothetical. It is the single easiest way to sail through this
# gate with a setup that is not actually done, and then be baffled in week five
# when the same repo fails on a different machine.
#
# So: parse the FILE, into its own dictionary. dotenv_values() does exactly that
# -- it reads the file and hands back what is in it, WITHOUT touching os.environ.
# No ambient variable can contaminate the answer.
file_key = None
env_error = None
if ENV_FILE.exists():
    try:
        from dotenv import dotenv_values

        file_key = dotenv_values(ENV_FILE).get("ANTHROPIC_API_KEY")
    except ImportError:
        # dotenv not installed yet -- the dependency check above already caught
        # that. Fall back to reading the file by hand so this check still means
        # something rather than silently degrading.
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("ANTHROPIC_API_KEY") and "=" in line:
                file_key = line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception as e:
        env_error = str(e)

check(
    "ANTHROPIC_API_KEY is in .env",
    bool(file_key),
    "put this line in .env:  ANTHROPIC_API_KEY=sk-ant-...\n"
    "          Get a key at https://console.anthropic.com -> API Keys.\n"
    "          No quotes, no spaces around the '=', no trailing spaces."
    + (f"\n          (error reading .env: {env_error})" if env_error else ""),
    fail_label="ANTHROPIC_API_KEY is NOT in .env",
)

# 4d. does it look like a real key?
#     Catches the placeholder-never-replaced case -- .env.example ships with
#     'sk-ant-your-key-here' in it, and a student who copies the file without
#     editing it has a .env that LOOKS right and fails later with a 401 that
#     explains nothing.
if file_key:
    placeholder_markers = (
        "your-key",
        "your_key",
        "YOUR-KEY",
        "YOUR_KEY",
        "here",
        "xxx",
        "XXX",
        "...",
        "<",
        ">",
    )
    is_placeholder = any(m in file_key for m in placeholder_markers)
    looks_real = file_key.startswith("sk-ant-") and len(file_key) > 30 and not is_placeholder
    check(
        "the key in .env looks like a real key",
        looks_real,
        "that value is not a usable key. It must start with sk-ant- and be\n"
        "          long. You are almost certainly still holding the PLACEHOLDER\n"
        "          from .env.example:\n"
        "              ANTHROPIC_API_KEY=sk-ant-your-key-here\n"
        "          Replace the whole right-hand side with your real key.",
        fail_label="the key in .env is NOT a real key (placeholder?)",
    )

# 4e. Is a DIFFERENT key hiding in the environment?
#
# You can have a perfectly good .env and STILL be running someone else's key,
# because a machine-wide environment variable takes precedence unless you load
# with override=True. Worth knowing about -- it is the reason your bill can be
# charged to a project you thought you had closed.
ambient = os.environ.get("ANTHROPIC_API_KEY")
if ambient:
    if not ENV_FILE.exists():
        print("  [note]  You have a machine-wide ANTHROPIC_API_KEY set, so some")
        print("          scripts will 'work' even with no .env at all. That is a")
        print("          trap: this repo is the deliverable, and it must carry its")
        print("          own .env or it will break on any other machine. Create it.")
    elif file_key and ambient != file_key:
        print("  [note]  The key in your .env is NOT the key in your environment.")
        print("          A machine-wide ANTHROPIC_API_KEY is set to something else.")
        print("          This course always loads .env with override=True, so the")
        print("          FILE wins -- but be aware the two disagree.")

# 5. can we actually write a validated log record?
if has_pkg and not missing:
    from aiedge import LogWriter

    try:
        tmp = Path(__file__).resolve().parent / "_gate_test.jsonl"
        log = LogWriter(assignment="a0", path=tmp)
        log.write(
            model="claude-haiku-4-5-20251001",
            input_tokens=1,
            output_tokens=1,
            latency_s=0.0,
            correctness="unk",
            extra={},
        )
        tmp.unlink()
        check("LogWriter can write and validate", True)
    except Exception as e:
        check("LogWriter can write and validate", False, str(e))
else:
    check(
        "LogWriter can write and validate", False, "fix the install / dependency FAILs above first"
    )

# 6. git
# shutil.which() searches PATH the way the shell does -- and it works identically
# on Windows, macOS and Linux. (The obvious alternative, shelling out with
# os.system("git --version > /dev/null"), is a Unix-ism: there is no /dev/null on
# Windows, so it fails on a machine that has git installed perfectly well.)
has_git = shutil.which("git") is not None
check("git is on PATH", has_git, "install git, or add it to PATH", fail_label="git is NOT on PATH")

# 6b. Are you pushing to YOUR repo, or to the template?
#     A student who clones the template instead of their own copy gets a 403 on
#     their first push, days later, with an error that does not explain the cause.
#     Better to say so now.
if has_git:
    remote = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    url = remote.stdout.strip()

    if remote.returncode != 0 or not url:
        # No remote at all. Either they downloaded a zip, or they ran `git init`
        # in a loose folder. Either way there is nowhere to push -- and the repo
        # IS the deliverable, so this is not a detail they can defer.
        check(
            "origin points at YOUR repo",
            False,
            "You have no repo to push to -- and the repo IS the product of\n"
            "          this course. You almost certainly downloaded a zip instead\n"
            "          of using the template.\n"
            "          Go to the link you were sent, click 'Use this template' to\n"
            "          create YOUR repo, then clone THAT.",
            fail_label="there is NO git remote named 'origin'",
        )

    elif "frankc" in url.lower():
        # They cloned the TEMPLATE rather than their own copy. This is the single
        # most expensive setup mistake available, because nothing goes wrong until
        # their first push -- days later -- and the 403 says nothing useful.
        #
        # And the obvious repair is a trap. `git remote set-url origin <theirs>`
        # LOOKS right, but a repo created by "Use this template" begins with its
        # own fresh initial commit. The history they just cloned shares no ancestor
        # with it, so the push is rejected for unrelated histories -- and now they
        # are being taught about --allow-unrelated-histories in week one, which is
        # a terrible use of week one.
        #
        # They have written no code yet. There is nothing to preserve. Say so.
        check(
            "origin points at YOUR repo",
            False,
            f"your 'origin' is the TEMPLATE:\n"
            f"            {url}\n"
            "          You cannot push there -- and you would not find out until\n"
            "          your first commit, days from now, via a 403 that explains\n"
            "          nothing.\n\n"
            "          Do NOT try to fix this with `git remote set-url`. A repo made\n"
            "          with 'Use this template' has its own initial commit, and this\n"
            "          history will not merge into it.\n\n"
            "          You have written nothing yet, so this costs you nothing:\n"
            "            1. Delete this folder.\n"
            "            2. On GitHub, open the template, click 'Use this template'\n"
            "               -> 'Create a new repository'.\n"
            "            3. Clone the repo THAT creates. Copy the URL from your\n"
            "               browser's address bar -- not from your email.",
            fail_label="your 'origin' is the TEMPLATE repo, not yours",
        )

    else:
        check("origin points at YOUR repo", True)

print()
if ok:
    print("  ALL PILLARS UP. Run hello_call.py, then go to MAKE 1.\n")
else:
    print("  Fix the FAILs above before going further.")
    print("  Every mystery error in this course traces back to one of these.\n")

    # Only print the install boilerplate if an INSTALL check is what failed.
    # A student whose only problem is a missing .env does not need three
    # paragraphs about editable installs -- and burying the one line that
    # matters under advice that does not apply is how good error messages
    # become ignored ones.
    if not (in_venv and has_pkg and not missing):
        print("  Most of these are the same fix, from the repo root:\n")
        print("      python -m pip uninstall -y aiedge")
        print("      python -m pip install -e .\n")
        print("  The uninstall first is not superstition. If an OLD copy of aiedge")
        print("  is sitting in site-packages -- from an earlier `pip install .`")
        print("  without the -e -- then installing again can leave that copy in")
        print("  place, and it will keep winning the import. Remove it, THEN")
        print("  install editable.\n")
        print("  Use `python -m pip`, not a bare `pip`. It guarantees the install")
        print("  lands in the SAME interpreter that is running this script -- which")
        print("  is the whole point of a virtual environment, and the thing that")
        print("  goes wrong most often.\n")
        print("  This interpreter:")
        print(f"      {sys.executable}")
        print("  That path must be inside your .venv. If it is not, your venv is")
        print("  not really active, whatever the prompt says.\n")

    sys.exit(1)
