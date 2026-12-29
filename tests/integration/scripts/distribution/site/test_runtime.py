"""The packages of the Python runtime: which ones, and that they are intact."""

from __future__ import annotations

import hashlib
import json
import re
from typing import TYPE_CHECKING

import pytest

from scripts.distribution.site.build import DEMO
from scripts.distribution.site.runtime import (
    PACKAGES,
    RUNTIME,
    RuntimeFileError,
    package_files,
)

if TYPE_CHECKING:
    from pathlib import Path

#: Dependencies by package, named in the two ways the real lock file uses.
_DEPENDS = {
    "pydantic": ["pydantic_core", "typing-extensions"],
    "pydantic-core": ["typing-extensions"],
    "typing-extensions": [],
    "micropip": [],
    "numpy": [],
}


def _file(name: str) -> str:
    return f"{name.replace('-', '_')}.whl"


def write_runtime(runtime: Path) -> None:
    """Write a stand-in runtime with all the packages of its lock file."""
    runtime.mkdir(parents=True)
    for name in RUNTIME:
        (runtime / name).write_text(name, encoding="utf-8")
    packages = {
        name: {
            "file_name": _file(name),
            "sha256": hashlib.sha256(name.encode()).hexdigest(),
            "depends": depends,
        }
        for name, depends in _DEPENDS.items()
    }
    for name in packages:
        (runtime / _file(name)).write_text(name, encoding="utf-8")
    lock = {"info": {"version": "1.2.3"}, "packages": packages}
    (runtime / "pyodide-lock.json").write_text(json.dumps(lock), encoding="utf-8")


def test_the_packages_are_those_the_page_loads_with_their_dependencies(
    tmp_path: Path,
) -> None:
    """A package the page does not load stays out of the site."""
    write_runtime(tmp_path / "pyodide")

    assert set(package_files(tmp_path / "pyodide")) == {
        _file(name) for name in _DEPENDS if name != "numpy"
    }
    for script in ("engine.js", "smoke.mjs"):
        source = (DEMO / script).read_text(encoding="utf-8")
        loaded = re.search(r"loadPackage\((\[.*?\])\)", source)
        assert loaded is not None
        assert tuple(json.loads(loaded[1])) == PACKAGES


@pytest.mark.parametrize(
    ("name", "content", "reason"),
    [
        ("pyodide-lock.json", None, "missing$"),
        ("typing_extensions.whl", None, r"missing, run demo/smoke\.mjs first"),
        ("micropip.whl", b"other", "not the file the lock file describes"),
    ],
)
def test_a_missing_or_changed_file_is_refused(
    tmp_path: Path, name: str, content: bytes | None, reason: str
) -> None:
    """Such a file never reaches the site."""
    write_runtime(tmp_path / "pyodide")
    if content is None:
        (tmp_path / "pyodide" / name).unlink()
    else:
        (tmp_path / "pyodide" / name).write_bytes(content)

    with pytest.raises(RuntimeFileError, match=reason):
        package_files(tmp_path / "pyodide")
