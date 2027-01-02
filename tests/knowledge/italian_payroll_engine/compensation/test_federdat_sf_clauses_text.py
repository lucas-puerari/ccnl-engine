"""Vigilanza FEDERDAT, trust services: CCNL of 4 May 2023 and 9 July 2026.

Level C is paid 1,534.00 from July 2026 (art. 156, p. 76); the hourly divisor
is 173.  PDF pages of the 2026 text unless stated.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-federdat-sf")

_CCNL = "vigilanza-privata-federdat-sf"
_HIRED = date(2026, 1, 1)


def _run(
    level: str = "C",
    month: int = 9,
    *,
    events: tuple[HolidayWorkEvent, ...] = (),
    funds: frozenset[str] | None = None,
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
    )
    if funds is None:
        return regular_period(month=month, employment=employment, events=events)
    return regular_period(
        month=month,
        employment=employment,
        employer=EmployerProfile(headcount=Headcount(50), contractual_funds=funds),
    )


def test_level_f_before_july_2026() -> None:
    """Art. 139 of the 2023 text (PDF p. 76): F is paid 865.68."""
    result = _run("F", 6)

    assert [i.amount for i in result.pay_items if "base_salary" in i.item_id] == [
        Decimal("865.68")
    ]


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (HolidayWorkKind.SUNDAY, "21.28"),
        (HolidayWorkKind.HOLIDAY, "21.28"),
        (HolidayWorkKind.NIGHT_SUNDAY, "26.60"),
        (HolidayWorkKind.NIGHT_HOLIDAY, "26.60"),
        (HolidayWorkKind.SATURDAY_SIXTH_DAY, "5.32"),
    ],
    ids=["sunday", "holiday", "sunday-night", "holiday-night", "sixth-day"],
)
def test_six_hours_with_a_premium(kind: HolidayWorkKind, paid: str) -> None:
    """Art. 143 (p. 72): 40% by day, 50% at night, 10% on the sixth day.

    The article names no base for the 10%: it is read on the hourly quota, the
    declared reading of the agreement.

    1,534.00 / 173 x 6 = 53.20: 21.28, 26.60 and 5.32.
    """
    event = HolidayWorkEvent(date(2026, 9, 13), hours=Decimal(6), kind=kind)
    result = _run(events=(event,))

    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal(paid)
    ]


def _fund_items(funds: frozenset[str]) -> dict[str, Decimal]:
    return {
        i.item_id.replace("_2026-09-regular", ""): i.amount
        for i in _run(funds=funds).pay_items
        if i.item_id.startswith("ebilav")
    }


def test_the_contributions_to_ebilav() -> None:
    """Art. 21 (p. 16): 0.20% from the employer and 0.10% from the worker.

    1,534.00 x 0.20% = 3.07 and x 0.10% = 1.53.
    """
    items = _fund_items(frozenset({"ebilav"}))

    assert (items["ebilav_er"], items["ebilav_emp"]) == (
        Decimal("3.07"),
        Decimal("1.53"),
    )


def test_the_contribution_to_the_health_fund() -> None:
    """Art. 64 (p. 34): 12.00 a month from the employer; 10% solidarity by statute."""
    items = _fund_items(frozenset({"ebilav_sanitario"}))

    assert (
        items["ebilav_sanitario_er"],
        items["ebilav_sanitario_solidarity"],
    ) == (Decimal("12.00"), Decimal("1.20"))
