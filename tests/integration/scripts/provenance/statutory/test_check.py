"""The statutory gate fails on assumed data of the year in force or the next."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import patch

from scripts.provenance.rules import PayableRule
from scripts.provenance.statutory import check
from scripts.provenance.statutory.check import DATASETS, gaps, main

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


def _tree(root: Path, year: int) -> None:
    for dataset in DATASETS:
        (root / dataset).mkdir(parents=True)
        (root / dataset / f"{year}.json").write_text("{}", encoding="utf-8")


def test_a_year_without_files_or_with_assumed_rules_has_gaps(tmp_path: Path) -> None:
    """A missing dataset and an assumed rule each name what blocks January."""
    _tree(tmp_path, 2027)
    (tmp_path / "sector" / "2027.json").unlink()
    rules = (
        PayableRule("contribution/2027.json", "inps", ("inps_employee",), "assumed"),
        PayableRule(
            "contribution/2027.json", "apprentice", ("inps_employee",), "verified"
        ),
        PayableRule("contribution/2026.json", "inps", ("inps_employee",), "assumed"),
    )
    assert gaps(2027, rules, tmp_path) == [
        "sector: no file for 2027",
        "contribution/2027.json: 1 assumed or missing rules",
    ]


def test_a_sourced_year_has_no_gap(tmp_path: Path) -> None:
    """Every dataset has its file and no rule is weak."""
    _tree(tmp_path, 2027)
    assert gaps(2027, (), tmp_path) == []


def _gaps_of(*years: int) -> Callable[[int], list[str]]:
    return lambda year: [f"sector: no file for {year}"] if year in years else []


def test_the_gate_waits_for_december() -> None:
    """In November the next year's gaps pass; on 1 December they fail."""
    with patch.object(check, "gaps", side_effect=_gaps_of(2027)):
        assert main(["--today", "2026-11-30"]) == 0
        assert main(["--today", "2026-12-01"]) == 1
    with patch.object(check, "gaps", return_value=[]):
        assert main(["--today", "2026-12-15"]) == 0


def test_the_gate_still_fails_after_new_year() -> None:
    """On 4 January 2027 the open gaps of 2027, now in force, still fail it."""
    with patch.object(check, "gaps", side_effect=_gaps_of(2027)):
        assert main(["--today", "2027-01-04"]) == 1
        assert main(["--today", "2027-06-30"]) == 1
    with patch.object(check, "gaps", side_effect=_gaps_of(2028)):
        assert main(["--today", "2027-01-04"]) == 0
