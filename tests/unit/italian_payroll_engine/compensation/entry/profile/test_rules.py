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
    assert band.includes(band.from_day, 121)
    assert not _CCNL.parameters.entry_profiles["ordinary_administrative_office_head"][
        1
    ].includes(_DAY, None)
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


_NEEDS_BEDS = (
    "EmployerProfile.licensed_beds",
    "this contractual profile requires the establishment's licensed beds",
)
_NOT_SELECTED = (
    "Employment.level_code",
    "state an in-force contractual profile and its licensed beds if required",
)


@pytest.mark.parametrize(
    ("profile", "period", "category", "error_text"),
    [
        ("classified_administrative_office_head", (2026, 3), None, _NEEDS_BEDS),
        ("ordinary_administrative_office_head", (2026, 3), None, _NEEDS_BEDS),
        ("ordinary_administrative_office_head", (2020, 9), None, _NOT_SELECTED),
        ("unknown", (2026, 3), None, _NOT_SELECTED),
        (
            "general_auxiliary",
            (2026, 3),
            WorkerCategory.IMPIEGATO,
            (
                "Employment.category",
                "contradicts the certified profile",
            ),
        ),
    ],
    ids=["banded", "open-bands", "not-in-force", "unknown", "category"],
)
def test_missing_beds_unknown_profiles_and_conflicting_categories_are_not_guessed(
    profile: str,
    period: tuple[int, int],
    category: WorkerCategory | None,
    error_text: tuple[str, str],
) -> None:
    """A required facility size or a legal category conflict blocks pricing."""
    request = replace(
        _request(f"profile:{profile}"),
        period_id=PeriodId(year=period[0], month=period[1]),
        category=category,
    )
    with pytest.raises(InvalidInputError) as error:
        with_entry_profile(request, _CCNL)
    assert error.value.field == error_text[0]
    assert error_text[1] in str(error.value)
    assert error.value.feature == "base_salary"


def test_a_profile_is_in_force_on_the_first_day_of_the_month() -> None:
    """A grade starting on the 1st applies to that month, one on the 2nd does not."""
    key = "ordinary_administrative_office_head"
    for day, banded_error in ((1, _NEEDS_BEDS), (2, _NOT_SELECTED)):
        bands = tuple(
            grade.model_copy(update={"from_day": date(2026, 3, day)})
            for grade in _CCNL.parameters.entry_profiles[key]
        )
        parameters = _CCNL.parameters.model_copy(
            update={"entry_profiles": {key: bands}}
        )
        ccnl = _CCNL.model_copy(update={"parameters": parameters})
        with pytest.raises(InvalidInputError) as error:
            with_entry_profile(_request(f"profile:{key}"), ccnl)
        assert error.value.field == banded_error[0]
        if day == 1:
            selected = with_entry_profile(_request(f"profile:{key}", 250), ccnl)
            assert selected.level_code == "D2"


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
