"""Signed ABI Art. 3(2), coordinated PDF pp. 11-12, CNEL 221747."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.rules import worked_weeks
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")

_WEEK = (Decimal(1),) * 5 + (Decimal(0),) * 2
_ROLE = frozenset({"complementary_reassigned"})


def _credit(month: int, roles: frozenset[str] | None = _ROLE) -> Decimal:
    """Return the accrued ROL twelfths in an ordinary 2026 run.

    Returns:
        The credited twelfths.
    """
    result = commercio_run(
        month=month, ccnl_id="bancari-abi", level_code="3A1", roles=roles
    )
    return next(
        b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    )


def test_weekly_credit() -> None:
    """Four weeks add 10h, EUR 133.82 at 3A1 (2742.34 / 204.92 * 10).

    Five weeks add 12.5h, EUR 167.27. The separate annual 7.4h
    accrues 7.4/12 hours in either month; a weekly credit is 12 twelfths.
    """
    rule = load_ccnl("bancari-abi").work_rules
    assert rule is not None
    assert rule.leave_rules is not None
    weekly = rule.leave_rules.permits[0].worked_week_hours
    assert weekly is not None
    assert weekly.hours == Decimal("2.5")
    assert weekly.role == "complementary_reassigned"
    assert _credit(4) == Decimal("127.4")
    assert _credit(5) == Decimal("157.4")
    assert _credit(4, frozenset()) == Decimal("7.4")
    assert _credit(4, None) == Decimal("7.4")


def test_week_end_absence_and_exit() -> None:
    """A whole week removes 2.5h (EUR 33.46); one day retains it.

    An exit on 10 April closes two weeks, not four: 5h, EUR 66.91.
    """
    period = EmploymentPeriod(date(2020, 1, 1))
    week = frozenset(date(2026, 4, d) for d in range(6, 12))
    assert worked_weeks(2026, 4, period, frozenset(), _WEEK) == 4
    assert worked_weeks(2026, 4, period, week, _WEEK) == 3
    assert worked_weeks(2026, 4, period, week - {date(2026, 4, 6)}, _WEEK) == 4
    exit_period = EmploymentPeriod(date(2020, 1, 1), date(2026, 4, 10))
    assert worked_weeks(2026, 4, exit_period, frozenset(), _WEEK) == 2
    assert worked_weeks(2026, 4, exit_period, week, _WEEK) == 1
    late_hire = EmploymentPeriod(date(2026, 4, 30))
    assert worked_weeks(2026, 4, late_hire, frozenset(), _WEEK) == 0


def test_whole_week_absence_in_the_run() -> None:
    """Six whole absent days cost 2.5h, one worked day restores EUR 33.46."""

    def credit(start: int) -> Decimal:
        """Return the ROL accrual from a whole-day unpaid absence.

        Returns:
            The credited twelfths.
        """
        result = commercio_run(
            AbsenceEvent(
                date(2026, 4, start),
                Decimal(8 * (12 - start)),
                end_date=date(2026, 4, 11),
                suspends_accrual=False,
                no_pay_due=True,
                working_days=12 - start,
            ),
            month=4,
            ccnl_id="bancari-abi",
            level_code="3A1",
            roles=_ROLE,
        )
        return next(
            b.accrued_twelfths
            for b in result.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.ROL
        )

    assert credit(6) == Decimal("97.4")
    assert credit(7) == Decimal("127.4")
