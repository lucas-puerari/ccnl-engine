"""Unit tests for the employer model and its headcount value object."""

from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from italian_payroll_engine.employer.inputs import (
    AgriculturalZone,
    EmployerActivity,
    EmployerProfile,
    Headcount,
    TaxSector,
)
from italian_payroll_engine.errors import InvalidInputError


class TestHeadcount:
    """Headcount counts at least the worker being paid."""

    def test_accepts_one(self) -> None:
        """A single employee is a valid headcount."""
        assert Headcount(1).value == 1

    @pytest.mark.parametrize("value", [0, -1])
    def test_rejects_below_one(self, value: int) -> None:
        """Zero or negative headcount is impossible."""
        with pytest.raises(
            InvalidInputError, match=r"Headcount\.value must be an int >= 1"
        ):
            Headcount(value)

    @pytest.mark.parametrize("value", [True, 1.5, "3"])
    def test_rejects_non_int(self, value: object) -> None:
        """Bools, floats and strings are not silently coerced."""
        with pytest.raises(InvalidInputError, match="must be an int"):
            Headcount(value)  # type: ignore[arg-type]


class TestEmployerProfile:
    """The employer carries a validated headcount and an optional activity."""

    def test_keeps_declared_headcount(self) -> None:
        """The declared headcount is kept as given."""
        assert EmployerProfile(headcount=Headcount(12)).headcount == Headcount(12)

    def test_requires_headcount(self) -> None:
        """No headcount is assumed: the employer must declare it."""
        with pytest.raises(TypeError, match="headcount"):
            EmployerProfile()  # type: ignore[call-arg]

    def test_activity_defaults_to_unknown(self) -> None:
        """An undeclared activity is unknown."""
        assert EmployerProfile(headcount=Headcount(3)).activity is None

    def test_normalizes_activity_value(self) -> None:
        """The string value of an activity is accepted and normalized."""
        employer = EmployerProfile(headcount=Headcount(3), activity="tourism")  # type: ignore[arg-type]
        assert employer.activity is EmployerActivity.TOURISM

    def test_rejects_unknown_activity(self) -> None:
        """An activity that names no known value is invalid input."""
        with pytest.raises(InvalidInputError, match="activity must be one of"):
            EmployerProfile(headcount=Headcount(3), activity="mining")  # type: ignore[arg-type]

    @pytest.mark.parametrize("value", [12, None])
    def test_rejects_raw_headcount(self, value: object) -> None:
        """A raw value is not accepted in place of a Headcount."""
        with pytest.raises(InvalidInputError, match="must be a Headcount"):
            EmployerProfile(headcount=value)  # type: ignore[arg-type]


def test_agricultural_zone_is_parsed_and_checked() -> None:
    """A zone given by value is the enum; anything else is rejected."""
    profile = EmployerProfile(
        headcount=Headcount(5),
        agricultural_zone="mountain",  # type: ignore[arg-type]
    )
    assert profile.agricultural_zone is AgriculturalZone.MOUNTAIN
    with pytest.raises(InvalidInputError, match="agricultural_zone"):
        EmployerProfile(
            headcount=Headcount(5),
            agricultural_zone="hilly",  # type: ignore[arg-type]
        )


def test_inps_sector_is_parsed_and_checked() -> None:
    """A sector given by value is the enum; an unknown one is rejected."""
    profile = EmployerProfile(
        headcount=Headcount(5),
        inps_sector="terziario",  # type: ignore[arg-type]
    )
    assert profile.inps_sector is TaxSector.TERZIARIO
    assert EmployerProfile(headcount=Headcount(5)).inps_sector is None
    with pytest.raises(InvalidInputError, match="inps_sector"):
        EmployerProfile(
            headcount=Headcount(5),
            inps_sector="logistica",  # type: ignore[arg-type]
        )


def test_the_days_the_firm_joined_its_funds_are_frozen() -> None:
    """A mapping of fund codes to dates, empty when nothing is stated."""
    days = {"fondo_est": date(2026, 3, 1)}
    profile = EmployerProfile(headcount=Headcount(5), funds_joined_on=days)
    days.clear()
    assert dict(profile.funds_joined_on) == {"fondo_est": date(2026, 3, 1)}
    assert dict(EmployerProfile(headcount=Headcount(5)).funds_joined_on) == {}


@pytest.mark.parametrize(
    "days",
    [
        ["fondo_est"],
        {" ": date(2026, 3, 1)},
        {1: date(2026, 3, 1)},
        {"fondo_est": "2026-03-01"},
        {"fondo_est": datetime(2026, 3, 1, tzinfo=UTC)},
        {"fondo_est": date(2026, 3, 1), "ebt": None},
    ],
    ids=["no-mapping", "blank", "no-code", "text", "datetime", "one-wrong"],
)
def test_other_joining_days_are_rejected(days: object) -> None:
    """The message names the field and what it takes."""
    with pytest.raises(InvalidInputError) as error:
        EmployerProfile(headcount=Headcount(5), funds_joined_on=days)  # type: ignore[arg-type]
    assert str(error.value).startswith(
        "EmployerProfile.funds_joined_on must map fund codes to dates; got "
    )
    assert error.value.field == "EmployerProfile.funds_joined_on"
    assert error.value.feature == "employer"


def test_the_day_of_the_platform_is_a_date() -> None:
    """None stated, none presented; anything but a date is rejected."""
    day = date(2026, 2, 10)
    stated = EmployerProfile(headcount=Headcount(5), platform_presented_on=day)
    assert stated.platform_presented_on == day
    assert EmployerProfile(headcount=Headcount(5)).platform_presented_on is None
    with pytest.raises(InvalidInputError, match="platform_presented_on"):
        EmployerProfile(
            headcount=Headcount(5),
            platform_presented_on="2026-02-10",  # type: ignore[arg-type]
        )
