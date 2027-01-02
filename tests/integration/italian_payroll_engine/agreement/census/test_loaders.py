"""The census of a CCNL is read from the bundle, when it has one."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.census import loaders
from italian_payroll_engine.errors import DataIntegrityError
from scripts.completeness.survey import load_survey, survey_gaps

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def _fresh_cache() -> Iterator[None]:
    loaders.load_census.cache_clear()
    yield
    loaders.load_census.cache_clear()


def _serve(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(loaders, "read_resource", lambda _path: text)


def test_a_ccnl_without_census_has_none() -> None:
    """No file: the CCNL is not censused, which is not an error."""
    assert loaders.load_census("no-such-ccnl") is None


def test_a_census_loads(monkeypatch: pytest.MonkeyPatch) -> None:
    """A file of schema 1 for the CCNL asked for loads."""
    _serve(monkeypatch, json.dumps({"schema_version": 1, "ccnl_id": "x"}))

    census = loaders.load_census("x")

    assert census is not None
    assert census.requirements == ()


def test_abi_cash_risk_census_declares_the_alternative_denominator() -> None:
    """Signed ABI CCNL art. 38 c. 13 p. 97, Annex 5 pp. 300-301.

    EUR 126.62 / 30 x 4/4 = EUR 4.22; a 37/5-hour denominator gives EUR 2.28.
    The census should disclose the alternative because neither clause names it.
    """
    census = loaders.load_census("bancari-abi")
    assert census is not None
    row = next(r for r in census.requirements if r.id == "risk_allowance_part_time")
    assert "full-time day" in row.remediation
    assert "EUR 2.28" in row.remediation


def test_abi_quadro_relocation_census_counts_household_help() -> None:
    """Signed ABI CCNL art. 97 c. 4 p. 234 and annex 7 p. 306.

    One moving day with a child and household help adds two shares of
    EUR 133.67 x 60% = EUR 80.20 each, yielding EUR 294.07 with the base.
    """
    census = loaders.load_census("bancari-abi")
    assert census is not None
    row = next(
        r
        for r in census.requirements
        if r.id == "relocation_allowance_quadri_settlement_diaria"
    )
    assert "household help" in row.remediation


def test_hospital_survey_and_census_have_matching_institutes_and_variants() -> None:
    """All documentary lines and census rows match in both directions."""
    slug = "sanita-privata-aiop-aris"
    census = loaders.load_census(slug)
    survey = load_survey(slug)
    assert census is not None
    assert survey is not None
    assert all(row.remediation.strip() for row in census.requirements)
    assert [
        gap
        for gap in survey_gaps(survey, census)
        if "no scenario" not in gap and gap != "survey perimeter not verified"
    ] == []


@pytest.mark.parametrize(
    ("text", "match"),
    [
        ("not json", "is not JSON"),
        ('{"schema_version": 1}', "is not a valid census"),
        ('{"schema_version": 2, "ccnl_id": "x"}', "must be schema 1 of 'x'"),
        ('{"schema_version": 1, "ccnl_id": "y"}', "must be schema 1 of 'x'"),
    ],
)
def test_a_malformed_census_raises(
    monkeypatch: pytest.MonkeyPatch, text: str, match: str
) -> None:
    """A file that is not the census of the CCNL is a data integrity error."""
    _serve(monkeypatch, text)

    with pytest.raises(DataIntegrityError, match=match):
        loaders.load_census("x")
