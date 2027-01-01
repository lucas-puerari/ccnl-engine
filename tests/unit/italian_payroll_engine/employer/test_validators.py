"""The days a firm joined its funds: fund codes to dates."""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    "joined",
    [
        [date(2026, 1, 1)],
        {"fund": "2026-01-01"},
        {"fund": datetime(2026, 1, 1, tzinfo=UTC)},
        {" ": date(2026, 1, 1)},
    ],
)
def test_what_is_not_fund_codes_to_dates_is_refused(joined: object) -> None:
    """The error names the field of the profile."""
    with pytest.raises(InvalidInputError) as error:
        EmployerProfile(headcount=Headcount(5), funds_joined_on=joined)  # type: ignore[arg-type]

    assert error.value.field == "EmployerProfile.funds_joined_on"
    assert error.value.feature == "employer"


def test_fund_codes_to_dates_are_kept() -> None:
    """The stated days are read back by fund code."""
    profile = EmployerProfile(
        headcount=Headcount(5), funds_joined_on={"fund": date(2026, 1, 1)}
    )

    assert profile.funds_joined_on == {"fund": date(2026, 1, 1)}


def test_the_public_life_insurance_is_a_boolean() -> None:
    """A text is refused, naming the field."""
    with pytest.raises(InvalidInputError) as error:
        EmployerProfile(headcount=Headcount(20), public_life_insurance="yes")  # type: ignore[arg-type]

    assert error.value.field == "EmployerProfile.public_life_insurance"
    stated = EmployerProfile(headcount=Headcount(20), public_life_insurance=False)
    assert stated.public_life_insurance is False
