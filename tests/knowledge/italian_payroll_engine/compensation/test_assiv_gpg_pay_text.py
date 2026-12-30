"""GPG pay: agreement of 16 February 2024 p. 2; 2013 arts. 56, 108, 111, 117."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Weekday,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _run(*events: HolidayWorkEvent, month: int = 4, **worker: object) -> PeriodResult:
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
    }
    fields.update(worker)
    return commercio_run(*events, month=month, **fields)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("level", "april", "december"),
    [("4", "1468.88", "1528.88"), ("6", "1293.87", "1350.44")],
)
def test_the_signed_gpg_minima(level: str, april: str, december: str) -> None:
    """The two levels printed explicitly in the 2024 agreement, p. 2."""
    for month, due in [(4, april), (12, december)]:
        result = _run(month=month, level_code=level)
        assert result.period_gross == Decimal(due)


@pytest.mark.parametrize(
    ("level", "april", "december"),
    [
        ("6", "1293.87", "1350.44"),
        ("5", "1393.87", "1450.44"),
        ("4", "1468.88", "1528.88"),
        ("3", "1651.31", "1723.31"),
        ("2", "1860.38", "1946.09"),
        ("1", "1992.60", "2086.89"),
        ("Q", "2319.03", "2434.74"),
    ],
)
def test_the_2026_tranches_at_each_level(level: str, april: str, december: str) -> None:
    """2024 agreement p. 2: IV gains 50 and 60, VI gains 47.14 and 56.57.

    Other levels use 2013 p. 74 parameters 132, 168, 200, 220, 270
    against IV 140; for example III: 1,591.31 + 50*168/140 = 1,651.31.
    """
    category = WorkerCategory.QUADRO if level == "Q" else WorkerCategory.OPERAIO
    for month, due in ((4, april), (12, december)):
        result = _run(month=month, level_code=level, category=category)
        assert result.period_gross == Decimal(due)


def test_a_half_time_guard_gets_half_the_minimum() -> None:
    """Art. 56 c. 3: 1,468.88 times 20 / 40 is 734.44."""
    result = _run(
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    assert result.period_gross == Decimal("734.44")


@pytest.mark.parametrize(
    ("hired", "steps"),
    [(date(2023, 3, 1), 1), (date(2004, 3, 1), 6)],
)
def test_six_triennial_steps_at_most(hired: date, steps: int) -> None:
    """Art. 111 p. 77: level 4 pays 21.13 each, from the next month."""
    result = _run(employment_period=EmploymentPeriod(hired))
    assert result.period_gross == Decimal("1468.88") + steps * Decimal("21.13")


def test_a_pre_2013_hire_at_the_six_step_maximum() -> None:
    """Art. 111 p. 77: six current level-4 steps, 6 * 21.13 = 126.78.

    This 1990 hire was already at the step ceiling when the 2013 rates
    changed; the printed rule revalues the existing maximum.
    """
    result = _run(employment_period=EmploymentPeriod(date(1990, 1, 1)))
    assert result.period_gross == Decimal("1595.66")


def test_the_fourteenth_pays_the_normal_month() -> None:
    """Art. 117 p. 81: a full July-June year gives one monthly pay by 15 July."""
    result = commercio_run(
        run=PayrollRun.fourteenth(2026, 6),
        month=6,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    assert result.period_gross == Decimal("1468.88")


def test_the_fourteenth_at_the_last_day_of_the_year_is_whole() -> None:
    """Art. 117 p. 81: a 30 June leaver earned all July-June ratei.

    At level 4, twelve twelfths of EUR 1,468.88 is EUR 1,468.88;
    payment is due no later than 15 July.
    """
    result = commercio_run(
        month=6,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 7, 1), date(2026, 6, 30)),
    )
    assert amounts(result, "extra_month_fourteenth") == [Decimal("1468.88")]
    continuing = commercio_run(
        run=PayrollRun.fourteenth(2026, 6),
        month=6,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
    )
    assert continuing.period_gross == Decimal("1468.88")
    day = load_ccnl("vigilanza-privata-assiv").parameters.fourteenth_payment_day
    assert day is not None
    assert (day.month, day.day) == (7, 15)


def test_the_holiday_on_the_weekly_rest_day_pays_one_daily_quota() -> None:
    """Arts. 88-89 pp. 61-62: 1 November 2026, 1468.88 / 26 = 56.50."""
    result = _run(month=11, weekly_rest_day=Weekday.SUNDAY)
    assert result.period_gross == Decimal("1525.38")


def test_ordinary_holiday_hours_are_paid_on_top_with_the_premium() -> None:
    """Arts. 89 and 116(a), pp. 62-63, 79: 67.93 of hours and 23.77 of premium.

    8 x 1468.88 / 173 = 67.93, "oltre alla retribuzione mensile di fatto",
    and 35% of it.
    """
    holiday = HolidayWorkEvent(
        date(2026, 4, 6), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
    )
    assert _run(holiday).period_gross - _run().period_gross == Decimal("91.70")


def test_sunday_hours_pay_the_printed_hourly_allowance() -> None:
    """Art. 108 p. 75: eight hours at 0.71 add 5.68 to monthly pay."""
    sunday = HolidayWorkEvent(
        date(2026, 4, 5), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )
    assert _run(sunday).period_gross - _run().period_gross == Decimal("5.68")
