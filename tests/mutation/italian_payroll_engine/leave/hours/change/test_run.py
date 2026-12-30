"""The pay in force on the day and at the end of a month whose terms change.

November 2026, a change on Monday 16, the employment ended on the 30th.
Commercio level 4, hired in 2020: 1,858.00 a month at 40 hours (1,292.46,
seniority 41.32, 524.22), 929.00 at 20.  A day is
a 26th, 71.461538 or 35.730769; an hour of permit is a 168th of the full-time
pay, 11.059524.  The month pays 12 of its 25 days before the change and 13
after it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts

_COMMERCIO = "commercio-confcommercio"
_AUTOSCUOLE = "autoscuole-unasca"
_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))
_HIRED = date(2020, 1, 1)
_ENDED = date(2026, 11, 30)
type _Terms = tuple[str, WeeklyHours]


def _balance(bucket: LeaveBucket, left: int) -> LeaveBalance:
    return LeaveBalance(
        bucket, 2025, Decimal(max(left, 0)) * 12, Decimal(max(-left, 0)) * 12
    )


def _run(
    before: _Terms,
    after: _Terms,
    *balances: LeaveBalance,
    ccnl_id: str = _COMMERCIO,
    commission: CommissionFacts | None = None,
) -> dict[str, Decimal]:
    """Return the items of a last month that changes terms on the 16th.

    Returns:
        The amount of each item, its id without the run.
    """
    opening = PeriodState.zero()
    account = LeaveAccount(balances)
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 11),
            payment_date=_ENDED,
            run=PayrollRun(RunKind.TERMINATION, 11, 2026),
            ccnl_id=ccnl_id,
            level_code=after[0],
            opening_state=replace(
                opening, accrual=replace(opening.accrual, leave=account)
            ),
            events=(NoticeIndemnityEvent(_ENDED),),
            roles=frozenset(),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            weekly_hours=after[1],
            full_time_weekly_hours=_FULL,
            commission=commission,
            month_segments=(
                MonthSegment(date(2026, 11, 1), *before),
                MonthSegment(date(2026, 11, 16), *after),
            ),
            employment_period=EmploymentPeriod(
                _HIRED,
                _ENDED,
                TerminationCause.DISMISSAL,
                just_cause=False,
                recover_excess_ferie=True,
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items} | {
        "notice": sum(
            (i.amount for i in result.pay_items if i.item_id.endswith("evt0")),
            Decimal(0),
        )
    }


_FERIE = _balance(LeaveBucket.FERIE, 10)
_PERMITS = _balance(LeaveBucket.EX_FESTIVITA, 16)


def test_the_end_after_a_rise_of_the_hours() -> None:
    """From 20 to 40 hours: everything at the full pay, 10 x 71.461538 of ferie.

    Permits 16 x 11.059524 = 176.95; notice one month with its two ratei,
    1,858.00 x 14/12 = 2,167.67.
    """
    items = _run(("4", _HALF), ("4", _FULL), _FERIE, _PERMITS)

    assert items["leave_ferie"] == Decimal("714.62")
    assert items["leave_ex_festivita"] == Decimal("176.95")
    assert items["notice"] == Decimal("2167.67")


def test_the_end_after_a_reduction_of_the_hours() -> None:
    """From 40 to 20 hours: the ferie keep the mean pay, 1,374.92 over 26.

    An hour of permit is worth the same at any hours, 176.95 for 16; the
    notice takes the pay in force, 929.00 x 14/12 = 1,083.83.
    """
    items = _run(("4", _FULL), ("4", _HALF), _FERIE, _PERMITS)

    assert items["leave_ferie"] == Decimal("528.82")
    assert items["leave_ex_festivita"] == Decimal("176.95")
    assert items["notice"] == Decimal("1083.83")


def test_ten_days_imported_at_full_time_before_a_half_time_exit() -> None:
    """Ten days at 1,858 / 26, not ten days at the current 929 / 26."""
    known = replace(_FERIE, hours_lots=((Decimal(120), Decimal(1)),))
    same_hours = ("4", _HALF)
    assert _run(same_hours, same_hours, _FERIE)["leave_ferie"] == Decimal("357.31")
    assert _run(same_hours, same_hours, known)["leave_ferie"] == Decimal("714.62")


def test_the_end_after_a_change_of_level() -> None:
    """From level 4 to level 3: 2,066.23 a month, 79.470385 a day of ferie.

    Notice of level 3: 45 calendar days, 1.5 months with the ratei, 3,615.87.
    """
    items = _run(("4", _FULL), ("3", _FULL), _FERIE, _PERMITS)

    assert items["leave_ferie"] == Decimal("794.70")
    assert items["leave_ex_festivita"] == Decimal("196.78")
    assert items["notice"] == Decimal("3615.87")


@pytest.mark.parametrize(
    ("before", "after"), [(_HALF, _FULL), (_FULL, _HALF)], ids=["rise", "reduction"]
)
def test_the_ferie_in_excess(before: WeeklyHours, after: WeeklyHours) -> None:
    """Autoscuole art. 22 c. 7, three days: at 805.90 over 22 both ways.

    The employer recovers no more than the lower of the two pays, 109.90.
    """
    excess = _balance(LeaveBucket.FERIE, -3)
    items = _run(("3", before), ("3", after), excess, ccnl_id=_AUTOSCUOLE)

    assert items["leave_ferie"] == Decimal("-109.90")


def test_the_commissions_come_on_top() -> None:
    """800 of commissions a month, from 40 to 20 hours, over 26 in all.

    Ten days of ferie at (1,374.92 + 800), and the two quotas of Sunday
    1 November (All Saints and the 4 November moved to it), before the change,
    at (1,858.00 + 800).
    """
    stated = CommissionFacts(twelve_month_average=Decimal(800))
    items = _run(("4", _FULL), ("4", _HALF), _FERIE, commission=stated)

    assert items["leave_ferie"] == Decimal("836.51")
    assert items["sunday_holiday"] == Decimal("204.46")
