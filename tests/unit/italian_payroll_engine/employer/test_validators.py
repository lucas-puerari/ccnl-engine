"""The days a firm joined its funds: fund codes to dates."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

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
    assert error.value.feature == "employer"
    stated = EmployerProfile(headcount=Headcount(20), public_life_insurance=False)
    assert stated.public_life_insurance is False


@pytest.mark.parametrize(
    ("name", "value"),
    [
        pytest.param("inail_rate", Decimal(0), id="zero-inail-rate"),
        pytest.param("bank_service_lapsed_hours", Decimal(0), id="zero-bank-hours"),
        pytest.param("bank_overtime_hourly_amount", Decimal(0), id="zero-bank-amount"),
        pytest.param("flexibility_programme_month", 1, id="january-programme-start"),
    ],
)
def test_inclusive_lower_bound_is_kept(name: str, value: Decimal | int) -> None:
    """Zero is a stated rate or bank value; January is the first programme month."""
    fields: dict[str, object] = {"headcount": Headcount(5), name: value}
    profile = EmployerProfile(**fields)  # type: ignore[arg-type]

    assert getattr(profile, name) == value


@pytest.mark.parametrize(
    ("name", "value", "message", "feature"),
    [
        ("flexibility_programme_month", 0, "an int >= 1 and <= 12", "employer"),
        ("headcount", "5", "a Headcount", "employer"),
        ("activity", 3, "one of", "employer"),
        ("agricultural_zone", 3, "one of", "employer"),
        ("inps_sector", 3, "one of", "employer"),
        ("contractual_funds", {3}, "must be a set of fund codes", "employer"),
        ("second_level_elements", "evr", "a tuple or a list", "second_level"),
        ("second_level_rates", "overtime", "a tuple or a list", "second_level"),
        pytest.param(
            "patron_saint_day", "04-31", "a valid MM-DD", "employer", id="april-31"
        ),
        pytest.param(
            "patron_saint_day", date(2026, 4, 30), "a str", "employer", id="date-object"
        ),
        ("territorial_shares", {"": Decimal("0.5")}, "lower snake case", "employer"),
        pytest.param(
            "inail_rate", True, "a finite Decimal", "employer", id="bool-rate"
        ),
        pytest.param("inail_rate", "none", "one of", "employer", id="unknown-coverage"),
        ("bank_service_lapsed_hours", Decimal("NaN"), "a finite Decimal", "employer"),
        ("seasonal_rate", Decimal("Infinity"), "a finite Decimal", "employer"),
        (
            "platform_presented_on",
            datetime(2026, 2, 10, tzinfo=UTC),
            "a date",
            "employer",
        ),
        ("subsector", " ", "a non-blank str", "employer"),
        ("fis_reduction", 1, "a bool", "employer"),
    ],
)
def test_invalid_field_identifies_what_to_correct(
    name: str, value: object, message: str, feature: str
) -> None:
    """Rejected inputs identify their exact field and the validating feature."""
    fields: dict[str, object] = {"headcount": Headcount(5), name: value}
    with pytest.raises(InvalidInputError, match=message) as error:
        EmployerProfile(**fields)  # type: ignore[arg-type]

    assert error.value.field == f"EmployerProfile.{name}"
    assert error.value.feature == feature
