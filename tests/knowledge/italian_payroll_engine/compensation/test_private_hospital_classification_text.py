"""Entry pay by certified job profile, Arts. 46, 52, 63-64 and Annex 6."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    ("profile", "gross"),
    [
        ("general_auxiliary", "1467.45"),
        ("legacy_specialised_auxiliary", "1566.67"),
        ("b_support_trade", "1579.86"),
        ("b3_qualified_profile", "1697.76"),
        ("c_concept_or_technical_profile", "1803.61"),
        ("d_health_technical_or_rehabilitation", "1953.87"),
        ("l19_accredited_educator", "1953.87"),
        ("administrative_coordinator", "2092.09"),
        ("specialist_nursing_or_technical_director", "2418.05"),
        ("scientific_director", "4185.33"),
        ("oss_initial", "1669.36"),
    ],
    ids=["A", "A3", "B", "B3", "C", "D", "L19", "D2", "DS4", "E2", "OSS"],
)
def test_entry_profile_prices_the_correct_grade(profile: str, gross: str) -> None:
    """March: Table 1 p. 104 by certified profile, not a separately supplied grade.

    D2 coordinator: 2,084.77 + 87.79/12. E2 scientific director:
    3,554.39 + 7,571.26/12. The other example profiles get tabellare only.
    """
    result = commercio_run(ccnl_id=_CCNL, level_code=f"profile:{profile}")
    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("profile", "beds", "gross"),
    [
        ("ordinary_administrative_office_head", 250, "2084.77"),
        ("ordinary_administrative_office_head", 251, "2217.30"),
        ("classified_administrative_office_head", 120, "2084.77"),
        ("classified_administrative_office_head", 121, "2217.30"),
        ("classified_administrative_office_head", 150, "2217.30"),
        ("classified_administrative_office_head", 151, "3103.32"),
        ("ordinary_administrative_director", 150, "2577.21"),
        ("ordinary_administrative_director", 151, "3103.32"),
        ("ordinary_administrative_director", 250, "3103.32"),
        ("ordinary_administrative_director", 251, "3899.56"),
    ],
    ids=[
        "office-250",
        "office-251",
        "classified-120",
        "classified-121",
        "classified-150",
        "classified-151",
        "director-150",
        "director-151",
        "director-250",
        "director-251",
    ],
)
def test_bed_bands_follow_the_establishment_type_not_headcount(
    profile: str, beds: int, gross: str
) -> None:
    """Arts. 52, 63-64: D4 adds 7.32; E and E1 at entry add 166.99.

    An ordinary director at 251 beds enters E2 and gets 345.17. Headcount
    is kept at 20 to distinguish the legal facility size fact.
    """
    employer = EmployerProfile(headcount=Headcount(20), licensed_beds=beds)
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code=f"profile:{profile}",
        employer=employer,
        employment_period=EmploymentPeriod(date(2025, 3, 1)),
    )
    assert result.period_gross == Decimal(gross)


def test_licensed_beds_cannot_default_to_headcount() -> None:
    """The classified office head's band requires establishment beds."""
    with pytest.raises(
        InvalidInputError, match="requires the establishment's licensed beds"
    ):
        commercio_run(
            ccnl_id=_CCNL,
            level_code="profile:classified_administrative_office_head",
            employer=EmployerProfile(headcount=Headcount(20)),
        )


@pytest.mark.parametrize(
    ("profile", "hire_year", "gross"),
    [
        ("rehab_day_outpatient_director", 2025, "2577.21"),
        ("rehab_day_outpatient_director", 2020, "2649.51"),
        ("rehab_full_service_director", 2025, "3389.52"),
    ],
    ids=["day-entry", "day-senior", "full-service"],
)
def test_rehab_director_pay_follows_service_mix_and_seniority(
    profile: str, hire_year: int, gross: str
) -> None:
    """Annex 6 p. 134: E + 2,003.85/12 or 2,871.50/12; E1 + 5,438.29/12."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code=f"profile:{profile}",
        employment_period=EmploymentPeriod(date(hire_year, 3, 1)),
    )
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    assert result.period_gross == Decimal(gross)
    assert tfr.inputs["base"] == Decimal(gross)


def test_two_initial_b_profiles_share_gross_but_not_legal_category() -> None:
    """Art. 46 p. 70: the B order clerk is impiegato; a B trade worker operaio."""
    order = commercio_run(
        ccnl_id=_CCNL,
        level_code="profile:order_clerk_or_computer_centre_operator",
        category=WorkerCategory.IMPIEGATO,
    )
    trade = commercio_run(
        ccnl_id=_CCNL,
        level_code="profile:b_support_trade",
        category=WorkerCategory.OPERAIO,
    )
    assert order.period_gross == trade.period_gross == Decimal("1579.86")
