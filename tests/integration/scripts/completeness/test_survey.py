"""Documentary clauses cannot disappear into the seeded census."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

import pytest
from pydantic import ValidationError

from ccnl_engine.agreement.census.models import Census
from scripts.completeness import report, survey

_TEXT = {
    "url": "https://example.org/signed.pdf",
    "sha256": "a" * 64,
    "version": "Signed edition",
    "signed_on": "2026-01-01",
}


def test_signed_clause_missing_everywhere_blocks_completeness() -> None:
    """The signed text has an institute absent from data, limits and capabilities."""
    reviewed = survey.Survey.model_validate({
        "ccnl_id": "fixture",
        "texts": [_TEXT],
        "institutes": [
            {
                "id": "extra_pay",
                "variant": "all",
                "clause": "Art. 8",
                "requirement_ids": [],
            }
        ],
        "perimeter_verified": True,
        "perimeter_reason": "All economic clauses in the signed text examined.",
    })
    census = Census(schema_version=1, ccnl_id="fixture", requirements=())
    errors = survey.survey_gaps(reviewed, census)
    row = report.CcnlCompleteness(
        ccnl_id="fixture",
        family="fixture",
        readiness="exploratory",
        census_rows=0,
        open_rows=(),
        census_errors=(),
        weak_rules=0,
        shared_weak_rules=0,
        limitations=(),
        outside_input=(),
        capabilities=(),
        survey_errors=errors,
    )
    assert "survey extra_pay: no requirement" in row.gaps
    assert not row.complete
    assert not replace(
        row, survey_errors=("empty census: perimeter not verified",)
    ).complete


def test_empty_census_requires_explicit_perimeter_verification() -> None:
    """An empty file is not proof of an empty documentary perimeter."""
    reviewed = survey.Survey.model_validate({"ccnl_id": "fixture", "texts": [_TEXT]})
    census = Census(schema_version=1, ccnl_id="fixture", requirements=())
    assert survey.survey_gaps(reviewed, census) == (
        "empty census: perimeter not verified",
        "survey perimeter not verified",
    )
    with pytest.raises(ValidationError):
        survey.Survey.model_validate({
            "ccnl_id": "fixture",
            "texts": [_TEXT],
            "perimeter_verified": True,
        })


def test_survey_baseline_never_grows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A newly missing survey cannot be inserted via baseline regeneration."""
    baseline = tmp_path / "baseline.json"
    baseline.write_text('["old", "removed"]\n')
    monkeypatch.setattr(report, "SURVEY_BASELINE", baseline)
    monkeypatch.setattr(report, "OUTPUT", tmp_path / "page.md")
    row = report.CcnlCompleteness(
        ccnl_id="old",
        family="fixture",
        readiness="exploratory",
        census_rows=0,
        open_rows=(),
        census_errors=(),
        weak_rules=0,
        shared_weak_rules=0,
        limitations=(),
        outside_input=(),
        capabilities=(),
        survey_errors=("survey missing",),
    )
    real = report.build_report
    monkeypatch.setattr(
        report,
        "build_report",
        lambda: replace(real(), rows=(row, replace(row, ccnl_id="new"))),
    )
    assert report.main(["--update-survey-baseline"]) == 1
    assert baseline.read_text() == '[\n  "old"\n]\n'
