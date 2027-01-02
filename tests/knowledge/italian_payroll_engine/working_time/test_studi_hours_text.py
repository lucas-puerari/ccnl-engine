"""Studi professionali: the overtime, the part time and the flexible weeks.

Testo ufficiale of April 2026, PDF pages.

- Art. 95 (p. 93): the overtime at the hourly quota with the superminimi, and
  15%, 30% on a holiday, 30% from 22 to 6, 50% on a holiday at night.
- Art. 93 (p. 92) leaves the ordinary work at night, "Maggiorazione
  retributiva" included, to the agreements of the professional areas.
- Art. 42 (p. 74): the supplementary hours at the retribuzione di fatto and
  40%; art. 45 (p. 75): a part time has the 170th of the full pay.
- Art. 40 c. 6 (p. 73): 10% on the hours an elastic clause moves, the rate of
  art. 42 on those it adds.
- Art. 58 (p. 81): an intermittent hour is a 170th of the month.
- Art. 92 (p. 91): 30 or 60 minutes of permit for a flexible week, the ones not
  taken "pagate con la maggiorazione prevista per le ore di straordinario".

Level 3, 1,750.37 a month: an hour 10.29629.

A programme of 2025 from January, 18 twelfths of an hour not taken, is paid in
June 2026: 1.5 x 10.29629 x 1.15 = 17.76.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    FlexibilityWeekEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_DAY = date(2026, 3, 10)
_SUPERMINIMO = (
    IndividualElement(
        "superminimo", Decimal(170), absorbable=False, as_of=date(2026, 1, 1)
    ),
)
_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _run(*events: Any, **worker: Any) -> Any:  # noqa: ANN401
    return commercio_run(
        *events,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        **worker,
    )


def _paid(kind: OvertimeKind, hours: int, **worker: Any) -> Decimal:  # noqa: ANN401
    result = _run(OvertimeEvent(_DAY, Decimal(hours), kind=kind), **worker)
    (paid,) = amounts(result, "2026-03-regular_evt0")
    return paid


@pytest.mark.parametrize(
    ("kind", "plain", "superminimo"),
    [
        (OvertimeKind.WEEKDAY, "23.68", "25.98"),
        (OvertimeKind.HOLIDAY, "26.77", "29.37"),
        (OvertimeKind.NIGHT, "26.77", "29.37"),
        (OvertimeKind.NIGHT_HOLIDAY, "30.89", "33.89"),
    ],
)
def test_two_hours_of_overtime(
    kind: OvertimeKind, plain: str, superminimo: str
) -> None:
    """2 x 10.29629 x 1.15, 1.30, 1.30 and 1.50; 1.00 more an hour with 170."""
    assert _paid(kind, 2) == Decimal(plain)
    assert _paid(kind, 2, individual_elements=_SUPERMINIMO) == Decimal(superminimo)


def test_an_ordinary_shift_at_night_needs_the_amount_of_its_agreement() -> None:
    """Refused without the amount; paid at the 24.71 the caller states."""
    with pytest.raises(MissingRuleError, match="night_shift supplement"):
        _run(ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT))
    stated = _run(ShiftWorkEvent(_DAY, Decimal("24.71")))

    assert stated.period_gross == Decimal("1775.08")


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (OvertimeKind.SUPPLEMENTARY, "57.66"),
        (OvertimeKind.ELASTIC_INCREASE, "57.66"),
        (OvertimeKind.ELASTIC_PLACEMENT, "4.12"),
    ],
)
def test_four_hours_of_a_part_timer(kind: OvertimeKind, paid: str) -> None:
    """4 x 10.29629 x 1.40; the hours moved are in the pay, 10% on top."""
    assert _paid(kind, 4, **_HALF) == Decimal(paid)


def test_the_fortieth_hour_is_the_last_ordinary_one() -> None:
    """Art. 90 (p. 89): the week of 40 hours is in the month, 170 hours."""
    assert _run().period_gross == Decimal("1750.37")
    assert abs(_paid(OvertimeKind.WEEKDAY, 170) - Decimal("1750.37") * 115 / 100) < 1


@pytest.mark.parametrize(
    ("worked", "permit"), [("44", "0.5"), ("48", "1")], ids=["to-44", "to-48"]
)
def test_a_flexible_week_gives_a_permit(worked: str, permit: str) -> None:
    """Half an hour or an hour in the bank, and nothing in the pay."""
    result = _run(FlexibilityWeekEvent(_DAY, Decimal(worked)))
    (bank,) = (
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FLESSIBILITA
    )

    assert result.period_gross == Decimal("1750.37")
    assert bank == Decimal(permit)


@pytest.mark.parametrize(
    ("month", "gross"), [(5, "1750.37"), (6, "1768.13")], ids=["may", "june"]
)
def test_the_hours_not_taken_are_paid_by_the_sixth_month(
    month: int, gross: str
) -> None:
    """Art. 92: nothing in May, 17.76 more with the June pay."""
    owed = LeaveBalance(LeaveBucket.FLESSIBILITA, 2025, Decimal(18), Decimal(0))
    zero = PeriodState.zero()
    opening = replace(
        zero, accrual=replace(zero.accrual, leave=LeaveAccount((owed,)))
    )
    employer = EmployerProfile(
        headcount=Headcount(10),
        flexibility_programme_month=1,
        permit_carryover=True,
    )

    result = _run(month=month, opening=opening, employer=employer)

    assert result.period_gross == Decimal(gross)
