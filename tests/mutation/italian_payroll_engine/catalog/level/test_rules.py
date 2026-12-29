"""The validity rule of a level, shared by the catalog and the payslip."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.level.rules import competence_day, level_in_force
from italian_payroll_engine.compensation.models import Level
from italian_payroll_engine.run.types import PeriodId


def _level(code: str, valid_until: date | None) -> Level:
    """Build a level paid from 2023 that ceases on *valid_until*.

    Returns:
        The level.
    """
    salary = ValidityPeriod(
        valid_from=date(2023, 1, 1), valid_until=None, value=Decimal(1000)
    )
    return Level(
        code=code,
        order=1,
        description=code,
        base_salary=TimeSeries(periods=(salary,)),
        valid_until=valid_until,
    )


#: Federdat servizi fiduciari: level F ceases on 1 July 2026.
_CEASED = _level("F", date(2026, 7, 1))
_OPEN = _level("E", None)


@pytest.mark.parametrize(
    ("day", "in_force"),
    [
        (date(2026, 6, 1), True),
        (date(2026, 6, 30), True),
        (date(2026, 7, 1), False),
        (date(2026, 7, 2), False),
    ],
)
def test_a_level_ceases_on_its_valid_until_day(day: date, in_force: bool) -> None:
    """The day before ``valid_until`` pays the level; that day does not."""
    assert level_in_force(_CEASED, day) is in_force


def test_a_level_without_valid_until_is_always_in_force() -> None:
    """No end date: any competence day pays the level."""
    assert level_in_force(_OPEN, date(2099, 12, 1)) is True


@pytest.mark.parametrize(
    ("period", "day"),
    [
        (PeriodId(2026, 6), date(2026, 6, 1)),
        (PeriodId(2026, 12), date(2026, 12, 1)),
        (PeriodId(2024, 1), date(2024, 1, 1)),
    ],
)
def test_the_competence_day_is_the_first_of_the_month(
    period: PeriodId, day: date
) -> None:
    """The payslip checks the level on the first day of its competence month."""
    assert competence_day(period) == day
