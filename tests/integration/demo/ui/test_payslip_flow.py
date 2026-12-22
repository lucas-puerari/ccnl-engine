"""What the payslip part of the demo sends, driven as a visitor would.

``payslip_flow.mjs`` runs ``demo/payslip.js`` in Node with a stand-in page,
Python and network, and reports each scenario: only the case shown can be
sent, once, and the confirmation names the case that left.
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


def test_a_field_changed_after_consent_withdraws_the_case(
    flow: dict[str, Any],
) -> None:
    """Consent on case A, then a part-time share of 0: nothing leaves.

    The engine refuses the share; the refused case is shown, to be sent
    only after a new consent.
    """
    result = flow["invalid_after_consent"]
    assert result["ready"]
    assert '"part_time": "0"' in result["shown"]
    assert {k: v for k, v in result.items() if k != "shown"} == {
        "ready": True,
        "consent": False,
        "button_disabled": True,
        "posts": 0,
    }


def test_a_slow_send_confirms_the_case_it_sent(flow: dict[str, Any]) -> None:
    """A double click sends once; another case compared meanwhile is not named."""
    result = flow["slow_send"]
    assert len(result["posts"]) == 1
    assert result["sent_is_shown"]
    assert result["status"] == "payslip.send.done:case-1"


def test_a_new_file_withdraws_the_consent(flow: dict[str, Any]) -> None:
    """The consent belongs to the case it was given to."""
    assert flow["new_file"] == {"consent": False, "button_disabled": True, "posts": 0}


def test_the_example_payslip_is_never_sent(flow: dict[str, Any]) -> None:
    """It is compared like any other; no case is shown and none leaves."""
    assert flow["sample"] == {
        "compare_shown": True,
        "note_shown": True,
        "send_shown": False,
        "button_disabled": True,
        "case_shown": False,
        "posts": 0,
    }


def test_another_language_keeps_the_corrections_and_the_consent(
    flow: dict[str, Any],
) -> None:
    """Only the texts are redrawn."""
    assert flow["language"] == {
        "fields_kept": True,
        "case_kept": True,
        "consent": True,
        "button_enabled": True,
    }


def test_the_download_is_the_case_on_the_page(flow: dict[str, Any]) -> None:
    """The file saved is the text shown, not a case built again."""
    assert flow["download"]


@pytest.mark.parametrize("outcome", ["success", "error", "scan"])
def test_a_reading_overtaken_by_a_later_file_changes_nothing(
    flow: dict[str, Any], outcome: str
) -> None:
    """A finishes after B was read, compared and consented to: B stays."""
    assert flow[f"late_{outcome}"] == {
        "fields_kept": True,
        "fields_of_b": True,
        "case_kept": True,
        "download_is_case": True,
        "consent": True,
        "button_enabled": True,
        "status": "payslip.read",
    }


def test_the_levels_are_those_of_the_contract_read(flow: dict[str, Any]) -> None:
    """Not those of the previous document; a manual change lists its own."""
    assert flow["levels"] == {"new_reading": True, "manual_change": True}


def test_each_outcome_of_a_comparison(flow: dict[str, Any]) -> None:
    """Refused: shown and sendable; incomplete: shown, nothing to send; failed: none.

    Every outcome withdraws the consent given to the case before; the
    assumptions are listed whenever the run was attempted.
    """
    assert flow["outcome_refused"] == {
        "consent": False,
        "compare_shown": True,
        "send_shown": True,
        "case_shown": True,
        "assumptions": True,
    }
    assert flow["outcome_incomplete"] == {
        "consent": False,
        "compare_shown": True,
        "send_shown": False,
        "case_shown": False,
        "assumptions": False,
    }
    assert flow["outcome_failed"] == {
        "consent": False,
        "compare_shown": False,
        "send_shown": False,
        "case_shown": False,
        "assumptions": False,
    }
