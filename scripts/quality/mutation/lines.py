"""Refuse a line of a mutated module that no mutation test runs.

mutmut mutates only the lines its tests run (``mutate_only_covered_lines``).
A line that none of them runs gets no mutant, so it lowers no score: the
campaign would skip it and say nothing.  This check reads the coverage of the
tests mutmut runs, alone, and names every such line of the modules in
``[tool.mutmut] source_paths``.

Usage::

    uv run pytest tests/mutation tests/unit --cov=italian_payroll_engine \
        --cov-fail-under=0 --cov-report=json:coverage.json
    uv run python scripts/quality/mutation/lines.py coverage.json

Exit codes:
    0   The mutation tests run every line of every module.
    1   A line is never run, or a module is missing from the report.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.quality.mutation.check import source_paths  # noqa: E402

__all__ = ["main", "never_run"]


def never_run(
    files: dict[str, dict[str, list[int]]], modules: tuple[str, ...]
) -> dict[str, list[int] | None]:
    """Return the lines of ``modules`` that the tests of the report never run.

    Args:
        files: The ``files`` of a coverage JSON report.
        modules: The mutated modules, relative to the repository.

    Returns:
        The lines by module, only for the modules with some; ``None`` for a
        module the report does not hold.
    """
    missing = {
        module: files[module]["missing_lines"] if module in files else None
        for module in modules
    }
    return {module: lines for module, lines in missing.items() if lines != []}


def main(report: Path) -> int:
    """Print the lines never run.

    Returns:
        The exit code.
    """
    files = json.loads(report.read_text(encoding="utf-8"))["files"]
    modules = source_paths()
    missing = never_run(files, modules)
    for module, lines in missing.items():
        found = "not in the report" if lines is None else ", ".join(map(str, lines))
        print(f"{module}: {found}")
    if missing:
        print(f"{len(missing)} modules hold lines that no mutation test runs")
        return 1
    print(f"the mutation tests run every line of {len(modules)} modules")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
