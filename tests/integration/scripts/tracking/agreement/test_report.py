"""The CNEL report: our codes, recent, newer than what we hold, safe text."""

from __future__ import annotations

import json
from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

from scripts.tracking.agreement import report
from scripts.tracking.agreement.report import Contract, contracts, recent, render

if TYPE_CHECKING:
    from pathlib import Path

_SINCE = date(2026, 9, 1)
_OURS = {"A001": [Contract("alfa", date(2026, 5, 1))]}


def _record(**changes: object) -> dict[str, Any]:
    return {
        "codiceCcnl": "A001",
        "idAccordo": 7,
        "dataStipula": "2026-10-01",
        "dataPubblicazione": "2026-11-01",
        "tipologiaAccordo": "Accordo di rinnovo",
        "titolo": "Rinnovo",
    } | changes


def test_the_contracts_are_read_by_code(tmp_path: Path) -> None:
    """Two files of a code go together; a contract without a code is out."""
    (tmp_path / "agreement").mkdir()
    for name, code, signed in (
        ("a", "A001", "2026-05-01"),
        ("b", "A001", None),
        ("c", "N/A", None),
    ):
        meta = {"ccnl_id": name, "cnel_code": code, "agreement_date": signed}
        path = tmp_path / "agreement" / f"{name}.json"
        path.write_text(json.dumps({"meta": meta}), encoding="utf-8")

    assert contracts(tmp_path) == {
        "A001": [Contract("a", date(2026, 5, 1)), Contract("b", None)]
    }


@pytest.mark.parametrize(
    ("changes", "listed"),
    [
        ({}, True),
        ({"dataPubblicazione": "2026-09-01"}, True),
        ({"dataPubblicazione": "2026-08-31"}, False),
        ({"dataPubblicazione": None}, False),
        ({"dataStipula": "2026-05-01"}, False),
        ({"dataStipula": "2026-05-02"}, True),
        ({"dataStipula": None}, True),
        ({"dataStipula": "not a date"}, True),
    ],
)
def test_only_recent_agreements_we_do_not_hold(
    changes: dict[str, Any], *, listed: bool
) -> None:
    """The publication opens the window; the signature tells if it is ours."""
    assert bool(recent([_record(**changes)], _OURS, _SINCE)) is listed


def test_one_contract_behind_is_enough() -> None:
    """A code of two contracts is listed while one of them lacks the date."""
    ours = {"A001": [Contract("a", date(2026, 12, 1)), Contract("b", None)]}

    assert recent([_record()], ours, _SINCE)


def test_the_newest_comes_first_and_other_codes_are_out() -> None:
    """Order by publication."""
    records = [
        _record(idAccordo=1),
        _record(idAccordo=2, dataPubblicazione="2026-12-01"),
        _record(idAccordo=3, codiceCcnl="Z999"),
    ]

    assert [r["idAccordo"] for r in recent(records, _OURS, _SINCE)] == [2, 1]


@pytest.mark.parametrize("records", [[], [{"code": "A001"}]])
def test_a_changed_archive_fails(records: list[dict[str, Any]]) -> None:
    """An empty or unknown format is no quiet week."""
    with pytest.raises(ValueError, match="none of our codes"):
        recent(records, _OURS, _SINCE)


def test_the_text_of_the_archive_cannot_act_in_the_issue() -> None:
    """A title with a mention, a link or a line break stays inline code."""
    page = render([_record(titolo="x` @someone\n- [x] [a](http://b)")], _OURS)

    assert "`x @someone - [x] [a](http://b)`" in page
    assert page.count("\n- ") == 1
    assert "`alfa`" in page
    assert "IODL 2.0" in page


def test_no_agreement_prints_nothing() -> None:
    """An empty text closes the issue."""
    assert not render([], _OURS)


def test_the_bundle_gives_the_codes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The command runs on the bundled contracts."""
    code = next(iter(contracts()))
    record = _record(codiceCcnl=code, dataStipula="2099-01-01")
    monkeypatch.setattr(report, "download", lambda: [record])

    assert report.main(["--today", "2026-11-15"]) == 0
    printed = capsys.readouterr()
    assert "agreement `7`" in printed.out
    assert f"1 of our {len(contracts())} codes found" in printed.err
