"""Servizi ambientali, art. 21 (p. 84): three days for the abolished holidays.

- C. 3: one for each of the Ascension, 29 June and 4 November in service.
- C. 2: a day left at the end of the year is paid with "una quota giornaliera della
  retribuzione globale del mese di dicembre", a twenty-sixth (art. 28 c. 2, p. 97).
- Appendix A (p. 183): the staff in service on 30 April 2008 keeps another
  treatment; not in the firms of Appendix B (p. 193).

C1 hired in 2014: 2148.77 + 69.73 + 10.33 = 2228.83, 85.72 a day.  The 50.00 of
the indennita integrativa are out (p. 92).  In 2026 the Ascension is on 14 May.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PeriodState,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.igiene_cases import HIRED_2014, worker
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_BUCKET = LeaveBucket.GIORNATE_PERMESSO


def _year(
    hired: date = HIRED_2014,
    *,
    taken: int = 0,
    firm: str | None = None,
    carried: bool | None = None,
) -> dict[int, PeriodResult]:
    """Run the months of 2026, or those from the hire.

    Returns:
        The payslips by month, ``taken`` days used in July.
    """
    first = hired.month if hired.year == 2026 else 1
    state, runs = PeriodState.zero(), {}
    employer = EmployerProfile(
        headcount=Headcount(80), subsector=firm, permit_carryover=carried
    )
    used = [LeaveTakenEvent(date(2026, 7, 8), _BUCKET, Decimal(taken))] if taken else []
    for month in range(first, 13):
        runs[month] = regular_period(
            employment=worker(hired=hired),
            month=month,
            events=tuple(used) if month == 7 else (),
            employer=employer,
            opening_state=state,
        )
        state = runs[month].closing_state
    return runs


def _paid(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if "giornate_permesso" in i.item_id),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("hired", "taken", "amount"),
    [
        (HIRED_2014, 0, "257.17"),
        (HIRED_2014, 1, "171.45"),
        # a new C1 has no steps: 2159.10 x 2 / 26 and x 3 / 26
        (date(2026, 6, 1), 0, "166.08"),
        (date(2026, 5, 14), 0, "249.13"),
        (date(2026, 5, 15), 0, "166.08"),
    ],
    ids=["whole_year", "one_taken", "from_june", "on_the_ascension", "the_day_after"],
)
def test_the_days_left_in_december(hired: date, taken: int, amount: str) -> None:
    """P. 84 cc. 2-3: 85.72 each, 257.17 for the three."""
    runs = _year(hired, taken=taken)
    assert _paid(runs[12]) == Decimal(amount)
    assert all(_paid(run) == 0 for month, run in runs.items() if month != 12)


def test_a_day_taken_leaves_the_month_whole() -> None:
    """P. 84 c. 1: "giorni di permesso individuale retribuito"."""
    plain, taken = _year(), _year(taken=1)
    assert taken[7].paid_gross == plain[7].paid_gross
    left = [
        b.residual
        for runs in (plain, taken)
        for b in runs[7].leave_balances
        if b.bucket is _BUCKET
    ]
    assert left == [2, 1]


@pytest.mark.parametrize("week", [6, 5, None])
def test_the_days_left_at_the_end(week: int | None) -> None:
    """P. 84 c. 3 and p. 87 cc. 2, 3 and 9, out in July after two holidays.

    The ferie of seven twelfths: 26 x 7/12 x 2228.83 / 26 on six days a week, and
    22 x 7/12 x 2228.83 / 22 on five.  Declared reading: the days of a year are
    worth a month of the retribuzione globale on both weeks.
    """
    state = PeriodState.zero()
    ended = EmploymentPeriod(
        HIRED_2014, date(2026, 7, 31), ended_by=TerminationCause.RESIGNATION
    )
    for month in range(1, 8):
        employed = worker(hired=HIRED_2014, full_time_week_days=week)
        result = regular_period(
            employment=employed
            if month < 7
            else replace(employed, employment_period=ended),
            month=month,
            opening_state=state,
        )
        state = result.closing_state
    assert _paid(result) == Decimal("171.45")
    (left,) = [
        i.amount for i in result.pay_items if i.item_id.startswith("leave_ferie")
    ]
    assert left == Decimal("1300.15")


def test_the_days_carried_by_agreement() -> None:
    """P. 84 c. 2: "fatte salve eventuali intese aziendali"."""
    assert _paid(_year(carried=True)[12]) == 0


@pytest.mark.parametrize(
    ("hired", "firm", "amount"),
    [
        (date(2008, 4, 30), None, "0"),
        # 188 months to January 2024: 188/36 x 20.92 = 109.25 of steps;
        # (2148.77 + 109.25 + 10.33) x 3 / 26
        (date(2008, 5, 1), None, "261.73"),
        (date(2008, 4, 30), "assoambiente_2016_regime", "261.73"),
    ],
    ids=["appendix_a", "hired_in_may", "appendix_b"],
)
def test_the_staff_of_2008(hired: date, firm: str | None, amount: str) -> None:
    """Pp. 183 and 193: Appendix A alone keeps another treatment."""
    assert _paid(_year(hired, firm=firm)[12]) == Decimal(amount)
