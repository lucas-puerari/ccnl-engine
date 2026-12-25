"""A row is closed as ``refused`` only for a decided case whose run stops."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from ccnl_engine.agreement.census.loaders import load_census
from ccnl_engine.agreement.census.models import Requirement, RuleState
from ccnl_engine.catalog.loaders import list_contracts, load_ccnl
from ccnl_engine.limitation.models import LimitationStatus
from scripts.completeness.refused import ACCEPTED, refused_errors
from scripts.completeness.stops import expects_refusal

if TYPE_CHECKING:
    from pathlib import Path

_PAIR = frozenset({("x", "a")})
_UNSOURCED = frozenset({"x/gap", "y/gap"})
_NO_DECISION = "refused without a decision of the maintainer"
_NO_LIMITATION = "refused without an unsourced limitation of the CCNL"
_NO_STOP = "refused without a scenario that stops"

_TESTS = """
import pytest

def test_stops():
    with pytest.raises(ValueError, match="annex 10"):
        run()

def test_any_error():
    with pytest.raises(ValueError):
        run()

def test_runs():
    assert run() == 1

def test_other_context():
    with open("f") as f, lock:
        f.read()

class TestGroup:
    def test_stops(self):
        with pytest.raises(ValueError, match="annex 10"):
            run()
"""


def _row(**fields: object) -> Requirement:
    return Requirement.model_validate({
        "id": "a",
        "institute": "overtime",
        "variant": "all",
        "source": {"document_id": "d", "section": "art. 1"},
        "state": "refused",
        "scenarios": ["t::test_stops"],
        "links": {"limitations": ["x/gap"]},
        "remediation": "Find the text.",
        **fields,
    })


def _errors(row: Requirement, *, stops: bool = True) -> tuple[str, ...]:
    return refused_errors(row, "x", _UNSOURCED, _PAIR, lambda _: stops)


def test_a_decided_row_that_stops_is_closed() -> None:
    """The three conditions hold: no error and no open work."""
    assert _errors(_row()) == ()
    assert not _row().open


def test_a_row_of_another_state_is_not_checked() -> None:
    """Only ``refused`` needs the decision, the gap and the stop."""
    assert _errors(_row(id="b", state="absent"), stops=False) == ()


@pytest.mark.parametrize(
    ("fields", "stops", "error"),
    [
        ({"id": "b"}, True, _NO_DECISION),
        ({"links": {}}, True, _NO_LIMITATION),
        ({"links": {"limitations": ["x/closed"]}}, True, _NO_LIMITATION),
        ({"links": {"limitations": ["y/gap"]}}, True, _NO_LIMITATION),
        ({"scenarios": []}, True, _NO_STOP),
        ({}, False, _NO_STOP),
    ],
    ids=[
        "not-in-the-list",
        "no-limitation",
        "limitation-not-unsourced",
        "limitation-of-another-ccnl",
        "no-scenario",
        "scenario-that-does-not-stop",
    ],
)
def test_each_condition_alone_fails_the_row(
    fields: dict[str, object], error: str, *, stops: bool
) -> None:
    """A row that misses one of them names it, and it alone."""
    assert _errors(_row(**fields), stops=stops) == (error,)


@pytest.mark.parametrize(
    ("scenario", "expected"),
    [
        ("t.py::test_stops", True),
        ("t.py::test_stops[concia]", True),
        ("t.py::TestGroup::test_stops", True),
        ("t.py::test_any_error", False),
        ("t.py::test_runs", False),
        ("t.py::test_other_context", False),
        ("t.py::test_gone", False),
        ("gone.py::test_stops", False),
        ("reference_case:x_1#gross", False),
    ],
)
def test_a_scenario_stops_when_it_expects_an_error_and_its_words(
    tmp_path: Path, scenario: str, *, expected: bool
) -> None:
    """An error of any kind, or none, proves no refusal."""
    (tmp_path / "t.py").write_text(_TESTS, encoding="utf-8")

    assert expects_refusal(scenario, tmp_path) is expected


def test_the_bundle_refuses_the_decided_rows_and_no_other() -> None:
    """The list and the censuses name the same rows, each with its proof."""
    refused = {
        (summary.ccnl_id, row.id): row
        for summary in list_contracts()
        if (census := load_census(summary.ccnl_id)) is not None
        for row in census.requirements
        if row.state is RuleState.REFUSED
    }
    unsourced = frozenset(
        limitation.id
        for ccnl_id in {pair[0] for pair in ACCEPTED}
        for limitation in load_ccnl(ccnl_id).limitations
        if limitation.status is LimitationStatus.UNSOURCED
    )

    assert set(refused) == ACCEPTED
    for (ccnl_id, _), row in refused.items():
        assert refused_errors(row, ccnl_id, unsourced) == ()
