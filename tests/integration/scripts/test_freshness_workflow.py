"""Exercise the statutory workflow without contacting GitHub."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

_WORKFLOW = Path(".github/workflows/freshness.yml")


def _script(step: str) -> str:
    """Extract a literal shell step from the workflow.

    Returns:
        The shell script.
    """
    text = _WORKFLOW.read_text(encoding="utf-8")
    block = text.split(f"      - name: {step}\n", 1)[1].split("\n      - name:", 1)[0]
    return "\n".join(
        line[10:] for line in block.split("        run: |\n", 1)[1].splitlines()
    )


@pytest.mark.parametrize(
    ("body", "success", "findings"),
    [
        ('print("The statutory data of 2026 are sourced."); return 0', True, ""),
        (
            'print("sector/2026.json: 2 assumed or missing rules"); return 1',
            True,
            "- sector/2026.json: 2 assumed or missing rules\n",
        ),
        (
            'print("sector: no file for 2026"); return 1',
            True,
            "- sector: no file for 2026\n",
        ),
        ('raise RuntimeError("crash")', False, None),
        ('print("sector: no file for 2026"); raise RuntimeError("crash")', False, None),
    ],
)
def test_statutory_list_requires_completed_check(
    tmp_path: Path, body: str, success: bool, findings: str | None
) -> None:
    """Only a complete check produces a list eligible for synchronization."""
    module = tmp_path / "scripts/provenance/statutory/check.py"
    module.parent.mkdir(parents=True)
    module.write_text(f"def main():\n    {body}\n", encoding="utf-8")
    result = subprocess.run(
        ["bash", "-e", "-c", _script("List statutory gaps")],
        cwd=tmp_path,
        env=os.environ | {"PYTHONPATH": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode == 0) is success
    if findings is not None:
        assert (tmp_path / "statutory.md").read_text(encoding="utf-8") == findings
        red_step = (
            _WORKFLOW
            .read_text(encoding="utf-8")
            .split("      - name: Statutory data still assumed\n", 1)[1]
            .splitlines()[0]
            .strip()
            .removeprefix("run: ")
        )
        red = subprocess.run(
            ["bash", "-e", "-c", red_step],
            cwd=tmp_path,
            check=False,
        )
        assert (red.returncode == 0) == (not findings)


def test_statutory_sync_and_failure_steps() -> None:
    """The issue is synced before gaps turn the job red."""
    text = (
        _WORKFLOW
        .read_text(encoding="utf-8")
        .split("  statutory:\n", 1)[1]
        .split("\n  staleness:", 1)[0]
    )
    assert text.index(
        '--title "Statutory data still assumed" --body-file statutory.md'
    ) < text.index("- name: Statutory data still assumed")
    assert "python scripts/tracking/issue/sync.py" in text
    assert "run: test ! -s statutory.md" in text
    assert "issues: write" in text
