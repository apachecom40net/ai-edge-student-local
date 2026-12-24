"""
aiedge -- the shared contract for AI Edge.

    from aiedge import LogWriter, validate_make, show_spec

That import works ONLY if the package is installed:

    pip install -e .

If you get `ModuleNotFoundError: No module named 'aiedge'`, you are either not
in your virtual environment, or you never ran the install. Both are MAKE 0
problems, and they will follow you all seven MAKEs if you leave them.

If you get `ImportError: attempted relative import with no known parent
package`, you tried to run a file INSIDE this package directly, like
`python aiedge/writer.py`. Don't. These are library modules. They get imported,
not executed.
"""

__version__ = "0.1.0"

from .paths import dotenv_path, here, repo_root
from .schema import PRICES, Correctness, LogEntry
from .specs import COVERAGE, SPECS, UNK_ALLOWED_THROUGH, show_spec, validate_make
from .writer import LogWriter, price_of

__all__ = [
    "here",
    "repo_root",
    "dotenv_path",
    "LogEntry",
    "Correctness",
    "PRICES",
    "LogWriter",
    "price_of",
    "SPECS",
    "COVERAGE",
    "UNK_ALLOWED_THROUGH",
    "show_spec",
    "validate_make",
]
