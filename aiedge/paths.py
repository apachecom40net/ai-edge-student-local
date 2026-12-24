"""
aiedge.paths -- so that WHERE you run a script from stops mattering.

The problem this solves:

    python run_experiment.py                      # cwd = make1_the_raw_call/
    python make1_the_raw_call/run_experiment.py   # cwd = repo root

Both are things people really do -- the second especially in VS Code, which
likes to run everything from the project root. But `Path("log.jsonl")` means
"log.jsonl in the CURRENT DIRECTORY", so those two commands write the log to two
DIFFERENT places. Then visualize.py cannot find it, and you get a confusing error
about an empty log when the log is sitting right there, one directory up.

The fix: anchor paths to the SCRIPT, not to the shell.

    from aiedge import here, repo_root

    log = LogWriter(assignment="a1", path=here(__file__) / "log.jsonl")

This is not a Windows problem or a Mac problem. It bites everyone. It just bites
Windows users more often, because VS Code on Windows defaults to running from
the workspace root.
"""

from pathlib import Path


def here(script_file: str) -> Path:
    """The directory containing the script -- regardless of where it was run from.

    Always pass `__file__`:

        LOG = here(__file__) / "log.jsonl"
    """
    return Path(script_file).resolve().parent


def repo_root(script_file: str) -> Path:
    """The repo root: the nearest ancestor holding pyproject.toml.

    This is where .env lives, and where you run `pip install -e .` from.
    """
    p = Path(script_file).resolve()
    for candidate in [p, *p.parents]:
        if (candidate / "pyproject.toml").exists():
            return candidate
    # Fall back to one level up from the script -- true for every MAKE directory.
    return p.parent.parent


def dotenv_path(script_file: str) -> Path:
    """Where the .env should be: the repo root."""
    return repo_root(script_file) / ".env"
