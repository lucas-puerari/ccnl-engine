"""What the payslip part of the demo shows, driven as a visitor would.

``payslip_flow.mjs`` runs ``demo/payslip.js`` in Node with a stand-in page
and Python, and reports each scenario: the comparison on the page is always
that of the fields and the file on it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

_HERE = Path(__file__).resolve().parent
_SCRIPT = _HERE.parents[3] / "demo" / "payslip.js"
_NODE = shutil.which("node")


@pytest.fixture(scope="module")
def flow() -> dict[str, Any]:
    """Run every scenario of the page once.

    Returns:
        The report of each scenario.
    """
    if _NODE is None:
        pytest.fail("node is needed to drive demo/payslip.js")
    completed = subprocess.run(
        [_NODE, str(_HERE / "payslip_flow.mjs"), str(_SCRIPT)],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    report: dict[str, Any] = json.loads(completed.stdout)
    return report


def test_a_change_clears_the_comparison(flow: dict[str, Any]) -> None:
    """A field edited or a new file: the old comparison is no longer shown."""
    assert flow["field_changed"] == {"before": True, "after": False}
    assert flow["new_file"] == {"shown": False, "status": "payslip.scan"}


def test_the_example_payslip_is_compared_and_named(flow: dict[str, Any]) -> None:
    """It is compared like any other, with a note that it is invented."""
    assert flow["sample"] == {"shown": True, "note_shown": True}


def test_another_language_keeps_the_corrections(flow: dict[str, Any]) -> None:
    """Only the texts are redrawn."""
    assert flow["language"] == {"fields_kept": True, "shown": True}


@pytest.mark.parametrize("outcome", ["success", "error", "scan"])
def test_a_reading_overtaken_by_a_later_file_changes_nothing(
    flow: dict[str, Any], outcome: str
) -> None:
    """A finishes after B was read and compared: B stays."""
    assert flow[f"late_{outcome}"] == {
        "fields_kept": True,
        "fields_of_b": True,
        "shown": True,
        "status": "payslip.read",
    }


def test_the_levels_are_those_of_the_contract_read(flow: dict[str, Any]) -> None:
    """Not those of the previous document; a manual change lists its own."""
    assert flow["levels"] == {"new_reading": True, "manual_change": True}


def test_only_a_field_that_was_read_has_a_mark(flow: dict[str, Any]) -> None:
    """The mark holds the line of the payslip the field comes from."""
    assert flow["sources"] == {"marks": 1, "text": True}


def test_each_outcome_of_a_comparison(flow: dict[str, Any]) -> None:
    """The assumptions are listed whenever the run was attempted."""
    assert flow["outcome_refused"] == {"shown": True, "assumptions": True}
    assert flow["outcome_incomplete"] == {"shown": True, "assumptions": False}
    assert flow["outcome_failed"] == {"shown": False, "assumptions": False}
