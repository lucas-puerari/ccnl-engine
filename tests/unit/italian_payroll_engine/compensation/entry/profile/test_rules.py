"""Direct checks of profile grade selection and establishment size facts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.profile.rules import (
    ProfileGrade,
    with_entry_profile,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("sanita-privata-aiop-aris")
_DAY = date(2026, 3, 1)


def _request(code: str, beds: int | None = None) -> PeriodCalculationRequest:
    """Construct an unsynthesised profile request.

    Returns:
        The request before resolving its level and category.
    """
    return PeriodCalculationRequest(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code=code,
        payment_date=_DAY,
        period_id=PeriodId(year=_DAY.year, month=_DAY.month),
        employer=EmployerProfile(headcount=Headcount(20), licensed_beds=beds),
    )


def test_grade_bounds_and_cutoff_are_checked() -> None:
    """An inclusive 121-150 band is inapplicable if beds or date are wrong."""
    band = _CCNL.parameters.entry_profiles["classified_administrative_office_head"][1]
    assert band.includes(_DAY, 121)
    assert not band.includes(_DAY, 120)
    assert not band.includes(_DAY, 151)
    assert not band.includes(_DAY, None)
    assert not band.includes(date(2020, 7, 1), 121)
    with pytest.raises(ValidationError, match="minimum beds cannot exceed"):
        ProfileGrade.model_validate({**band.model_dump(), "minimum_beds": 151})


def test_profile_selects_a_grade_category_and_pay_roles() -> None:
    """An explicit level remains unchanged; a classified office at 121 is D4."""
    ordinary = _request("A1")
    assert with_entry_profile(ordinary, _CCNL) is ordinary
    classified = with_entry_profile(
        _request("profile:classified_administrative_office_head", 121), _CCNL
    )
    assert classified.level_code == "D4"
    assert classified.category is WorkerCategory.IMPIEGATO
    assert classified.roles == frozenset({"specific_qualified_office"})
    trade = with_entry_profile(_request("profile:b_support_trade"), _CCNL)
    assert trade.category is WorkerCategory.OPERAIO
    assert trade.roles is None


def test_missing_beds_unknown_profiles_and_conflicting_categories_are_not_guessed() -> (
    None
):
    """A required facility size or a legal category conflict blocks pricing."""
    with pytest.raises(InvalidInputError, match="licensed beds"):
        with_entry_profile(
            _request("profile:classified_administrative_office_head"), _CCNL
        )
    with pytest.raises(InvalidInputError, match="in-force contractual profile"):
        with_entry_profile(_request("profile:unknown"), _CCNL)
    request = replace(
        _request("profile:general_auxiliary"), category=WorkerCategory.IMPIEGATO
    )
    with pytest.raises(InvalidInputError, match="contradicts the certified profile"):
        with_entry_profile(request, _CCNL)
    with pytest.raises(InvalidInputError, match="licensed_beds"):
        _request("profile:general_auxiliary", 0)


@pytest.mark.parametrize(
    ("beds", "grade", "roles"),
    [
        (120, "D2", {"existing_role"}),
        (121, "D4", {"existing_role", "specific_qualified_office"}),
        (150, "D4", {"existing_role", "specific_qualified_office"}),
        (151, "E1", {"existing_role", "qualifying_administrative_lead"}),
        (200, "E1", {"existing_role", "qualifying_administrative_lead"}),
        (201, "E1", {"existing_role", "qualifying_senior_office"}),
    ],
)
def test_the_bed_band_selects_exactly_one_grade(
    beds: int, grade: str, roles: set[str]
) -> None:
    """Test both endpoints of the middle band and the adjacent classifications."""
    request = replace(
        _request("profile:classified_administrative_office_head", beds),
        roles=frozenset({"existing_role"}),
        category=WorkerCategory.IMPIEGATO,
    )
    result = with_entry_profile(request, _CCNL)
    assert result.level_code == grade
    assert result.category is WorkerCategory.IMPIEGATO
    assert result.roles == frozenset(roles)
