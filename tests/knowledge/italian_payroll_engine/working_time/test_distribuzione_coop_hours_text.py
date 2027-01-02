"""Distribuzione cooperativa: overtime, part time and directive staff.

Text of 2011 (CNEL 92765): art. 126 c. 1, p. 80, the overtime at the hour "della
retribuzione di fatto" with a premium "sulla quota oraria della retribuzione
normale"; art. 187, divisors 165 at 38 hours, 168 at 40, 182 at 42; art. 202
c. 3, p. 106, overtime out of the TFR; art. 123 c. 1, p. 79, the staff with
directive duties works after hours "senza compenso".  Renewal of 2024 (CNEL
183889): art. 108 c. 3, p. 54, supplementary hours at 35%; art. 109, pp. 55-56,
hours moved 1.5%, hours added 36.5%, or at least 155 euro a year; art. 147,
p. 59, 40 hours and divisor 168 in the small firms.

Level 4 earns 1,764.02, level 1 2,533.96.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    amount,
    items,
    run,
)

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_PART_TIME = {
    "weekly_hours": WeeklyHours(Decimal(24)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _hours(hours: int, kind: OvertimeKind = OvertimeKind.WEEKDAY) -> OvertimeEvent:
    return OvertimeEvent(date(2026, 3, 10), Decimal(hours), kind=kind)


def test_a_superminimo_enters_the_hour_and_not_the_premium() -> None:
    """2,064.02 / 165 + 20% of 1,764.02 / 165 = 12.5092 + 2.1382 = 14.65."""
    extra = (IndividualElement("superminimo", Decimal(300)),)
    result = run(3, _hours(1), employment={"individual_elements": extra})

    assert amount(result, "_evt0") == Decimal("14.65")


@pytest.mark.parametrize(
    ("week", "pay"), [(38, "128.29"), (40, "126.00"), (42, "116.31")]
)
def test_ten_hours_at_the_divisor_of_the_week(week: int, pay: str) -> None:
    """1,764.02 / 165, 168 or 182, by 10 hours and 1.20."""
    hours = WeeklyHours(Decimal(week))
    result = run(3, _hours(10), employment={"full_time_weekly_hours": hours})

    assert amount(result, "_evt0") == Decimal(pay)


def test_a_small_firm_works_40_hours() -> None:
    """Art. 147: the overtime of a small firm on the divisor 168, 126.00."""
    result = run(
        3,
        _hours(10),
        employment={"full_time_weekly_hours": WeeklyHours(Decimal(40))},
        employer={"subsector": "piccola_impresa_minore"},
    )

    assert amount(result, "_evt0") == Decimal("126.00")


@pytest.mark.parametrize(("hours", "quota"), [(0, "121.85"), (10, "121.21")])
def test_the_overtime_is_out_of_the_tfr(hours: int, quota: str) -> None:
    """1,764.02 / 13.5 = 130.67 with the ten hours or without.

    The 0.50% of L. 297/1982 is off the whole pay: 8.82, then 1,892.31 x 0.5%
    = 9.46.
    """
    result = run(3, *((_hours(hours),) if hours else ()))
    accrued = sum(
        e.amount for e in result.ledger_entries if e.account.value == "tfr_accrual"
    )

    assert accrued == Decimal(quota)


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, "141.75"),
        (OvertimeKind.ELASTIC_PLACEMENT, "1.58"),
        (OvertimeKind.ELASTIC_INCREASE, "143.33"),
    ],
)
def test_ten_hours_of_a_part_time_of_24_on_40(kind: OvertimeKind, pay: str) -> None:
    """10.5001 x 10 by 1.35, by 0.015 and by 1.365; the month is 60%, 1,058.41."""
    result = run(3, _hours(10, kind), employment=_PART_TIME)

    assert amount(result, "_evt0") == Decimal(pay)
    assert items(result, "base_salary") == {"base_salary": Decimal("741.86")}


def test_the_yearly_allowance_takes_the_place_of_the_premium() -> None:
    """155 / 12 = 12.92 a month; nothing for the hours moved."""
    result = run(
        3,
        _hours(10, OvertimeKind.ELASTIC_PLACEMENT),
        employment={**_PART_TIME, "elastic_clause_allowance": Decimal(155)},
    )
    allowance = amount(result, "clausole_elastiche_2026-03-regular")

    assert allowance.quantize(Decimal("0.01")) == Decimal("12.92")
    assert amount(result, "_evt0") == Decimal("0.00")


@pytest.mark.parametrize(
    ("roles", "pay"), [({"preposto_direzione"}, "0.00"), ((), "92.14")]
)
def test_directive_staff_is_not_paid_overtime(
    roles: set[str] | tuple[()], pay: str
) -> None:
    """Level 1, five hours: nothing, or 2,533.96 / 165 x 1.2 x 5 = 92.14."""
    result = run(3, _hours(5), level="1", employment={"roles": frozenset(roles)})

    assert amount(result, "_evt0") == Decimal(pay)
