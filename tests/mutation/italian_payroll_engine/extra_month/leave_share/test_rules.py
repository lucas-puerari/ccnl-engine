"""The maternity share when the contract or the work pattern says little."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.leave_share.rules import (
    LeaveShare,
    leave_share,
    maternity_share,
    with_leave_share,
)
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)


def test_leave_days_include_the_end_but_not_the_next_day() -> None:
    """A two-day leave contains exactly its two calendar dates."""
    event = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 2))

    assert leave_share(Decimal("0.2"), (event,)) == LeaveShare(
        frozenset({date(2026, 3, 1), date(2026, 3, 2)}), Decimal("0.2")
    )


def test_no_share_does_not_consume_events() -> None:
    """An unused iterable remains available to its caller."""
    event = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 2))
    events = iter((event,))

    assert leave_share(None, events) is None
    assert next(events) == event


def test_day_based_share_excludes_leave_and_respects_termination() -> None:
    """Ten service days, five at 20%, pay six days of the rateo."""
    schedule = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "tredicesima", 12)
    rule = MonthAccrualRule(
        min_days=None, comparison=AccrualComparison.SERVICE_DAYS_365
    )
    employment = EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 10))
    accrual = ExtraMonthAccrual.of(schedule, 2026, employment, rule=rule)
    leave = absence_days(date(2026, 1, 1), date(2026, 1, 5))

    paid = with_leave_share(accrual, frozenset(), LeaveShare(leave, Decimal("0.2")))

    assert round(paid.scale, 10) == Decimal("0.6")


def test_a_contract_without_work_rules_pays_the_whole_rateo() -> None:
    """No clause to read: no share."""
    ccnl = load_ccnl("istituzioni-servizi-socio-assistenziali-anaste")
    assert maternity_share(ccnl.model_copy(update={"work_rules": None})) is None


def test_the_share_leaves_out_the_months_a_vertical_part_time_does_not_work() -> None:
    """August off, July on leave at 20%: 10 whole and 0.2 of 11 ratei."""
    schedule = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "tredicesima", 12)
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {8})
    accrual = ExtraMonthAccrual.of(schedule, 2026, pattern=pattern)
    july = absence_days(date(2026, 7, 1), date(2026, 7, 31))
    share = LeaveShare(july, Decimal("0.2"))

    paid = with_leave_share(accrual, frozenset(), share, pattern)

    assert paid.scale == Decimal("10.2") / 11
