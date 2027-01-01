"""A line that no mutation test runs is named, never skipped."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from scripts.quality.mutation import lines

if TYPE_CHECKING:
    from pathlib import Path

_FILES: dict[str, dict[str, list[int]]] = {
    "src/whole.py": {"missing_lines": []},
    "src/gap.py": {"missing_lines": [12, 13]},
    "src/outside.py": {"missing_lines": [1]},
}


def test_only_the_gaps_of_the_mutated_modules_are_named() -> None:
    """A module the report does not hold is a gap too."""
    modules = ("src/whole.py", "src/gap.py", "src/absent.py")
    assert lines.never_run(_FILES, modules) == {
        "src/gap.py": [12, 13],
        "src/absent.py": None,
    }


@pytest.mark.parametrize(
    ("modules", "code", "said"),
    [
        (("src/whole.py",), 0, "every line of 1 modules"),
        (("src/whole.py", "src/gap.py"), 1, "src/gap.py: 12, 13"),
        (("src/absent.py",), 1, "src/absent.py: not in the report"),
    ],
)
def test_a_gap_fails_the_check(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    modules: tuple[str, ...],
    code: int,
    said: str,
) -> None:
    """The line is printed with its module."""
    report = tmp_path / "coverage.json"
    report.write_text(json.dumps({"files": _FILES}), encoding="utf-8")
    monkeypatch.setattr(lines, "source_paths", lambda: modules)
    assert lines.main(report) == code
    assert said in capsys.readouterr().out
