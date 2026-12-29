"""The Python runtime of the demo: which files a page loads, and their check.

The ``pyodide`` package of npm holds the runtime but not the Python packages
its lock file lists.  ``demo/smoke.mjs`` loads the same packages as the page,
and Pyodide saves them beside the runtime: run it before the site is built.
The site then serves everything itself, and a visit sends no request to
another host.
"""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

#: Packages ``demo/engine.js`` loads; their dependencies follow.
PACKAGES: Final = ("pydantic", "micropip")
#: Files of the runtime the browser loads, with its licence and source address.
RUNTIME: Final = (
    "pyodide.js",
    "pyodide.asm.js",
    "pyodide.asm.wasm",
    "python_stdlib.zip",
    "pyodide-lock.json",
    "package.json",
    "README.md",
)


class RuntimeFileError(Exception):
    """A file of the runtime is missing or is not the one of the lock file."""


def _key(name: str) -> str:
    """Give the two spellings of a package in the lock file one form.

    Returns:
        ``name`` in lower case with dashes.
    """
    return name.lower().replace("_", "-")


def package_files(runtime: Path) -> tuple[str, ...]:
    """Return the files of the packages the demo loads, dependencies included.

    Args:
        runtime: Directory of the ``pyodide`` package.

    Returns:
        The names of the files, each with the hash the lock file gives.

    Raises:
        RuntimeFileError: When a file is missing or has another hash.
    """
    lock = runtime / "pyodide-lock.json"
    if not lock.is_file():
        msg = f"{lock}: missing"
        raise RuntimeFileError(msg)
    entries = json.loads(lock.read_text(encoding="utf-8"))["packages"]
    packages = {_key(name): entry for name, entry in entries.items()}
    files: dict[str, None] = {}
    wanted = [_key(name) for name in PACKAGES]
    while wanted:
        entry = packages[wanted.pop()]
        name: str = entry["file_name"]
        if name in files:
            continue
        path = runtime / name
        if not path.is_file():
            msg = f"{path}: missing, run demo/smoke.mjs first"
            raise RuntimeFileError(msg)
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            msg = f"{path}: not the file the lock file describes"
            raise RuntimeFileError(msg)
        files[name] = None
        wanted += [_key(depends) for depends in entry["depends"]]
    return tuple(files)
