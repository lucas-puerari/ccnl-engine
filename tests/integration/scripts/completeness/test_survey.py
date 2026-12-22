"""Documentary clauses cannot disappear into the seeded census."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

import pytest
from pydantic import ValidationError

from ccnl_engine.agreement.census.models import Census
from scripts.completeness import quotes, report, survey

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


def _institute(variant: str, **quoted: object) -> dict[str, object]:
    return {
        "id": "sickness",
        "variant": variant,
        "clause": "Art. 187",
        **quoted,
    }


def test_an_institute_may_have_several_variants() -> None:
    """One institute, two variants; the same pair twice is refused."""
    two = survey.Survey.model_validate({
        "ccnl_id": "fixture",
        "texts": [_TEXT],
        "institutes": [_institute("ordinary"), _institute("apprentice")],
    })

    assert [i.variant for i in two.institutes] == ["ordinary", "apprentice"]
    with pytest.raises(ValidationError, match="institute and variant"):
        survey.Survey.model_validate({
            "ccnl_id": "fixture",
            "texts": [_TEXT],
            "institutes": [_institute("ordinary"), _institute("ordinary")],
        })
    with pytest.raises(ValidationError, match="does not list"):
        survey.Survey.model_validate({
            "ccnl_id": "fixture",
            "texts": [_TEXT],
            "institutes": [_institute("ordinary", text=1)],
        })


def test_the_quotes_are_found_again_on_their_page(tmp_path: Path) -> None:
    """A quote split across lines is found; a wrong page or a missing one is not."""
    page = tmp_path / ("a" * 64)
    page.mkdir()
    (page / "179.txt").write_text(
        "2) 75% (settanta-\ncinque per cento)   per i giorni dal 4° al 20°;",
        encoding="utf-8",
    )
    reviewed = survey.Survey.model_validate({
        "ccnl_id": "fixture",
        "texts": [_TEXT],
        "institutes": [
            _institute(
                "ordinary",
                page=179,
                quote="75% (settantacinque per cento) per i giorni",
            ),
            _institute("wrong", page=179, quote="90% per i giorni"),
            _institute("unread", page=180, quote="anything"),
            _institute("unquoted"),
        ],
        "exclusions": [{"institute": "x", "clause": "Art. 1", "reason": "none"}],
    })

    assert quotes.missing_quotes(reviewed, tmp_path) == [
        "sickness: quote not on page 179 of Signed edition",
        "sickness: no text of page 180 of Signed edition",
    ]


def test_the_quote_check_runs_on_a_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command checks the survey of a CCNL and fails without one."""
    monkeypatch.setattr(survey, "DIRECTORY", tmp_path)
    (tmp_path / "fixture.json").write_text(
        '{"ccnl_id": "fixture", "texts": [' + _json(_TEXT) + "]}", encoding="utf-8"
    )

    assert quotes.main(["fixture", "--texts", str(tmp_path)]) == 0
    assert quotes.main(["absent", "--texts", str(tmp_path)]) == 1


def _json(value: dict[str, str]) -> str:
    return json.dumps(value)


@pytest.mark.parametrize(
    ("state", "gap"), [("not_applicable", False), ("absent", True)]
)
def test_a_not_applicable_row_needs_no_scenario(state: str, *, gap: bool) -> None:
    """An excluded variant states its reason; an open row still needs a test."""
    reviewed = survey.Survey.model_validate({
        "ccnl_id": "fixture",
        "texts": [_TEXT],
        "institutes": [
            {
                "id": "extra_pay",
                "variant": "all",
                "clause": "Art. 8",
                "requirement_ids": ["extra_pay_all"],
            }
        ],
        "perimeter_verified": True,
        "perimeter_reason": "All economic clauses in the signed text examined.",
    })
    census = Census.model_validate({
        "schema_version": 1,
        "ccnl_id": "fixture",
        "requirements": [
            {
                "id": "extra_pay_all",
                "institute": "extra_pay",
                "variant": "all",
                "source": {"document_id": "fixture", "section": "Art. 8"},
                "state": state,
                "remediation": "Art. 8 excludes the variant.",
            }
        ],
    })

    errors = survey.survey_gaps(reviewed, census)

    assert ("survey extra_pay: no scenario extra_pay_all" in errors) is gap
