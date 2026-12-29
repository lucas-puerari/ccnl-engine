"""Signed ABI coordinated art. 66(3, 12), PDF pp. 172, 174-175."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.sickness.counting.rules import with_window_counting
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.cumulation.year.minimum import last_period
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_last_episode_keeps_the_statutory_minimum_after_rolling_comporto() -> None:
    """Art. 66(3), p. 172: 30 days full, then 60 at half for <10 years.

    If the 48-month aggregate is exhausted, a new episode still pays
    EUR 100 on its 30th day, EUR 50 on its 31st, zero after day 90,
    given an illustrative EUR 100 daily wage. The employer elects the window.
    """
    agreement = with_window_counting(load_ccnl("bancari-abi"), True)
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    exhausted = CcnlDay(True, Decimal(0), Decimal(0))
    assert last_period(rules, 0, 30, exhausted).rate * 100 == 100
    assert last_period(rules, 0, 31, exhausted).rate * 100 == 50
    assert last_period(rules, 0, 91, exhausted) == exhausted


def test_a_month_of_requested_post_comporto_leave_has_no_wages() -> None:
    """Art. 66(12), p. 174: leave after comporto is unpaid.

    March 3A1 pay of EUR 2,742.34 is withheld, not paid as illness.
    The firm certifies the request, its 8-month and rolling 12-month caps.
    """
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal("162.8"),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
        reason="leave_after_comporto",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), leave)
    assert result.unpaid_absence_deduction == Decimal("2742.34")
