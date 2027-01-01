"""The maternity share when the contract or the work pattern says little."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.leave_share.rules import (
    LeaveShare,
    maternity_share,
    with_leave_share,
)
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)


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
