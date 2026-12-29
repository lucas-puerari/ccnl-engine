"""Chimica PMI art. 21 (Chimica - Concia, testo 2010, PDF pp. 149-150).

"A. fino a 10 anni: 4 settimane.  B. da oltre 10 a 18 anni: - lavoratori di
cui al gruppo 4) dell'art. 11: 4 settimane + 3 giorni [...] - lavoratori di
cui gruppi 1), 2) e 3) dell'art. 11; 5 settimane; C. oltre i 18 anni: -
lavoratori di cui al gruppo 4) dell'art. 11: 5 settimane".  A week is five
working days (p. 150); group 4 are the operai.

Renewal of 26 July 2016 (p. 8): "a far data dal 01/01/2017 ciascuna fascia di
anzianità agli effetti della suddetta maturazione viene incrementata di mesi 12":
11 years, 132 months, and 19 years, 228 months.

The end of the employment.  "La giornata è pari ad un quinto dell'orario medio
settimanale" (p. 150), 7.5 of the 37.5 hours, and an hour is the monthly pay over
175: at level D, 2,267.00 x 7.5 / 175 = 97.1571 a day.  Ten days left, and a
twelfth of twenty more, 1.6667, for a month of more than 15 days:

- end on 15 September: 10 x 97.1571 = 971.57;
- end on 16 September: 11.6667 x 97.1571 = 1,133.50.

The shifts 3x7 and 2x7 have "40 ore settimanali", "al lordo delle riduzioni" (art. 12
A3, p. 116): a day is 8 hours, 2,267.00 x 8 / 175 = 103.6343, ten are 1,036.34.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.day_off.rules import day_off_pay
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_DAY = date(2026, 3, 1)


@pytest.mark.parametrize(
    ("months", "operai", "others"),
    [(0, 20, 20), (131, 20, 20), (132, 23, 25), (227, 23, 25), (228, 25, 25)],
)
def test_the_ferie_by_group_and_seniority(
    months: int, operai: int, others: int
) -> None:
    """Operai 20, 23, 25 days; impiegati, quadri and intermedi 20, 25."""
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    assert work.leave_rules is not None
    operaio = work.leave_rules_by_category[WorkerCategory.OPERAIO]

    assert (
        operaio.annual_days(months, _DAY),
        work.leave_rules.annual_days(months, _DAY),
    ) == (Decimal(operai), Decimal(others))


def _paid_at_the_end(ended: int, roles: frozenset[str]) -> Decimal:
    left = LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(120), Decimal(0))
    month = run(
        9,
        roles=roles,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        hired=date(2025, 1, 1),
        ended=date(2026, 9, ended),
        leave=(left,),
    )

    return paid(month, "leave_ferie_2026-09-regular")


@pytest.mark.parametrize(
    ("ended", "due"), [(15, "971.57"), (16, "1133.50")], ids=["15-days", "16-days"]
)
def test_the_ferie_left_are_paid_at_the_end(ended: int, due: str) -> None:
    """A day is 7.5 hours; a month of more than 15 days matures a twelfth."""
    assert _paid_at_the_end(ended, frozenset()) == Decimal(due)


@pytest.mark.parametrize("shift", ["turno_3x7", "turno_2x7"])
def test_a_day_of_the_continuous_shifts_is_eight_hours(shift: str) -> None:
    """A fifth of a week of 40 hours."""
    assert _paid_at_the_end(15, frozenset({shift})) == Decimal("1036.34")


@pytest.mark.parametrize(
    ("roles", "due"), [({"turno_3x7"}, "200"), (set(), "187.5")], ids=["3x7", "day"]
)
def test_a_day_taken_is_the_day_paid_at_the_end(roles: set[str], due: str) -> None:
    """Two days of an average of 2,187.50: over 21.875, or 23.3333 by day."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            roles=frozenset(roles), weekly_hours=None, full_time_weekly_hours=None
        ),
    )
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")

    pay = day_off_pay(ccnl, request, _DAY, Decimal("2187.50"), (), Decimal(2))

    assert round(pay, 4) == Decimal(due)
