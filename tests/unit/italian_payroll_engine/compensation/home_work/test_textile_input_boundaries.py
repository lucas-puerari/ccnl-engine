"""Direct rejection of malformed home-work remuneration inputs."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    "field",
    [
        "tariff_minutes",
        "piecework_share",
        "daily_ancillary",
        "night_hours",
        "holiday_hours",
        "night_holiday_hours",
    ],
)
@pytest.mark.parametrize(
    "wrong",
    [
        "1",
        object(),
        [],
        1.5,
        True,
        Decimal("NaN"),
        datetime(2026, 1, 1, tzinfo=UTC),
    ],
)
def test_optional_home_work_amount_rejects_wrong_type(
    field: str, wrong: object
) -> None:
    """Every new optional amount accepts only a finite Decimal or None."""
    with pytest.raises(InvalidInputError, match=f"HomeWorkFacts.{field}"):
        HomeWorkFacts(Decimal(0), **{field: cast("Decimal", wrong)})


def test_optional_home_work_amounts_are_absent_by_default() -> None:
    """None records no further tariff minutes, premiums or ancillary pay."""
    facts = HomeWorkFacts(Decimal(0))
    assert (
        facts.tariff_minutes,
        facts.piecework_share,
        facts.daily_ancillary,
        facts.night_hours,
        facts.holiday_hours,
        facts.night_holiday_hours,
    ) == (None, None, None, Decimal(0), Decimal(0), Decimal(0))


def test_the_ern_part_cannot_exceed_the_whole_tariff() -> None:
    """The contribution of the fund is on a part of the tariff."""
    assert HomeWorkFacts(Decimal(10), ern_tariff_pay=Decimal(10)).tariff_pay == 10
    with pytest.raises(InvalidInputError) as error:
        HomeWorkFacts(Decimal(10), ern_tariff_pay=Decimal("10.01"))

    assert str(error.value) == "ERN-only tariff cannot exceed the full tariff"
    assert (error.value.field, error.value.feature) == (
        "HomeWorkFacts.ern_tariff_pay",
        "base_salary",
    )
