"""Ristorazione collettiva: the pay of the general part (CCNL 8 February 2018).

Level 4, EUR 1,652.69 to August 2026 and 1,692.69 from September (accordo
integrativo of 26 June 2024, p. 3, the table of art. 1 c. 1 par. II):

- art. 163 (PDF p. 119): the contingenza, 524.94, is in the amount;
  1,167.75 + 524.94 = 1,692.69;
- art. 159 (p. 116): a day is 1/26; two unpaid days of August are 2 x 1,652.69
  / 26 = 127.13;
- art. 160: an hour is 1/172, 9.6087; art. 124 (p. 99): ten night hours at 25%
  are 24.02; art. 132 (p. 103): eight hours on 2 June are 76.87 and 20%,
  15.37;
- art. 182 (pp. 126-127): "sei scatti", every four years; level 4 has 33.05, so
  66.10 after eight years and 198.30 at most;
- arts. 183-184: the 13th has the scatti, the 14th "gli scatti di anzianità
  maturati" out;
- art. 154 (p. 114): the function allowance of the quadri, 75 and 70;
- art. 78 and 84 (pp. 79 and 82): a part time is paid by its share, 20 of 40
  hours 826.35, eight weekend hours of level 6 1,458.31 / 5 = 291.66;
- art. 79 c. 5 (p. 80): two supplementary hours with 30%, 24.98;
- art. 131 c. 4 (p. 102): a holiday on the weekly rest is "una giornata di
  retribuzione"; 1 November 2026 is a Sunday, 1,692.69 / 26 = 65.10, and the
  one of 8 December, a Tuesday not worked, is in the month (c. 3);
- art. 68 c. 1 (p. 74): the professional apprentice has 80%, 85% and 90% of the
  pay of the level by the year, 1,322.15, 1,404.79 and 1,487.42;
- art. 58 c. 1 (p. 67): the pay of the higher duties done.  Level 6 with ten of
  26 days at level 5: 1,458.31 x 16 / 26 + 1,543.86 x 10 / 26 = 1,491.21.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


def _paid(result: PeriodResult, part: str) -> list[str]:
    return [str(i.amount) for i in result.pay_items if part in i.item_id]


def _part_time(hours: str) -> dict[str, WeeklyHours]:
    return {
        "weekly_hours": WeeklyHours(Decimal(hours)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }


def test_the_contingency_is_in_the_monthly_amount() -> None:
    """Art. 163: 1,167.75 of paga base and 524.94 of contingenza."""
    paid = _paid(run(9, ccnl=CATERING), "base_salary")

    assert paid == [str(Decimal("1167.75") + Decimal("524.94"))]


@pytest.mark.parametrize(
    ("month", "event", "amounts"),
    [
        (
            8,
            AbsenceEvent(
                date(2026, 8, 4),
                Decimal(16),
                end_date=date(2026, 8, 5),
                working_days=2,
                suspends_accrual=False,
            ),
            ["127.13"],
        ),
        (8, NightShiftEvent(event_date=date(2026, 8, 4), hours=Decimal(10)), ["24.02"]),
        (
            6,
            HolidayWorkEvent(event_date=date(2026, 6, 2), hours=Decimal(8)),
            ["15.37", "76.87"],
        ),
    ],
    ids=["two-days-over-26", "night-hours-over-172", "holiday-worked"],
)
def test_the_day_and_the_hour(month: int, event: WorkEvent, amounts: list[str]) -> None:
    """Arts. 124, 132, 159 and 160."""
    assert sorted(_paid(run(month, ccnl=CATERING, events=(event,)), "_evt0")) == (
        amounts
    )


@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("4", date(2018, 1, 1), ["66.10"]),
        ("4", date(1990, 1, 1), ["198.30"]),
        ("Qa", date(2018, 1, 1), ["81.60"]),
        ("6s", date(2018, 1, 1), ["62.50"]),
        ("7", date(2018, 1, 1), ["60.94"]),
        ("4", date(2023, 1, 1), []),
    ],
)
def test_the_increments_of_art_182(level: str, hired: date, amount: list[str]) -> None:
    """One every four years, six at most, in the amount of the level."""
    result = run(8, ccnl=CATERING, hired=hired, employment={"level_code": level})

    assert _paid(result, "seniority") == amount


def test_the_thirteenth_has_the_increments_and_the_fourteenth_does_not() -> None:
    """Level 4 with two increments: 1,692.69 + 66.10 and, in June, 1,652.69."""
    old = date(2018, 1, 1)
    december = run(
        12, ccnl=CATERING, hired=old, payroll=PayrollRun.thirteenth(2026, 12)
    )
    june = run(6, ccnl=CATERING, hired=old, payroll=PayrollRun.fourteenth(2026, 6))

    assert _paid(december, "base_salary") + _paid(december, "seniority") == [
        "1692.69",
        "66.10",
    ]
    assert _paid(june, "base_salary") + _paid(june, "seniority") == ["1652.69"]


@pytest.mark.parametrize(
    ("level", "allowance"), [("Qa", ["75.00"]), ("Qb", ["70.00"]), ("1", [])]
)
def test_the_function_allowance_of_the_quadri(level: str, allowance: list[str]) -> None:
    """Art. 154: 75 euro to the A and 70 to the B."""
    result = run(8, ccnl=CATERING, employment={"level_code": level})

    assert _paid(result, "IND_FUN") == allowance


@pytest.mark.parametrize(
    ("level", "hours", "amount"),
    [("4", "20", "826.35"), ("6", "8", "291.66")],
    ids=["half-time", "weekend"],
)
def test_a_part_time_is_paid_by_its_share(level: str, hours: str, amount: str) -> None:
    """Arts. 78 and 84 c. 1: the share of the forty hours."""
    result = run(
        3, ccnl=CATERING, employment={"level_code": level, **_part_time(hours)}
    )

    assert _paid(result, "base_salary") == [amount]


def test_the_supplementary_hours_have_thirty_percent() -> None:
    """Art. 79 c. 5: the 30% stands for the extra months, the ferie and the TFR."""
    event = OvertimeEvent(
        date(2026, 3, 10), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
    )
    result = run(3, ccnl=CATERING, events=(event,), employment=_part_time("20"))

    assert _paid(result, "_evt0") == ["24.98"]


def test_the_higher_duties_have_their_own_pay() -> None:
    """Art. 58 c. 1: level 5 for ten of the 26 days of March."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=CATERING,
            level_code="6",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "6"),
                MonthSegment(date(2026, 3, 10), "5"),
                MonthSegment(date(2026, 3, 21), "6"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert _paid(result, "base_salary") == ["1491.21"]


@pytest.mark.parametrize(
    ("month_of_training", "amount"),
    [(6, "1322.15"), (18, "1404.79"), (30, "1487.42")],
)
def test_the_professional_apprentice_has_a_share_of_the_level(
    month_of_training: int, amount: str
) -> None:
    """Art. 68 c. 1: 80%, 85% and 90% of 1,652.69 by the year."""
    contract = Apprentice(month_of_training, track="professionalizzante")
    result = run(3, ccnl=CATERING, employment={"contract_type": contract})

    assert _paid(result, "base_salary") == [amount]


@pytest.mark.parametrize(
    ("month", "holiday"), [(11, ["65.10"]), (12, [])], ids=["rest-day", "weekday"]
)
def test_a_holiday_on_the_rest_day_is_a_day_of_pay(
    month: int, holiday: list[str]
) -> None:
    """Art. 131 cc. 3-4: 1/26 more on the Sunday, nothing off on a weekday."""
    result = run(month, ccnl=CATERING)

    assert _paid(result, "base_salary") == ["1692.69"]
    assert _paid(result, "holiday") == holiday
