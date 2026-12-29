"""Signed coordinated art. 38(16)(e), PDF pp. 99-100, CNEL 221747.

A part-time 3A1 worker elects to recover two supplementary hours rather
than receive two hours of cash. Full-time hourly pay is EUR 2,742.34 / 204.92
= EUR 13.38; cash would be EUR 26.76, banked pay is EUR 0.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_worker_election_replaces_supplementary_cash_with_two_hours_rest() -> None:
    """Two hours recovered pay zero; cash choice pays 2 x EUR 13.38."""

    def run(banked: bool) -> PeriodResult:
        return _run(
            "3A1",
            PayrollRun.regular(2026, 3),
            OvertimeEvent(
                date(2026, 3, 10),
                Decimal(2),
                kind=OvertimeKind.SUPPLEMENTARY,
                banked=banked,
            ),
            weekly_hours=WeeklyHours(Decimal("18.5")),
        )

    cash, bank = run(False), run(True)
    cash_items = sum(
        (item.amount for item in cash.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    )
    bank_items = sum(
        (item.amount for item in bank.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    )
    assert cash_items == Decimal("26.76")
    assert bank_items == Decimal("0.00")
    cash_balance = cash.closing_state.accrual.leave.balance(LeaveBucket.BANCA_ORE, 2026)
    bank_balance = bank.closing_state.accrual.leave.balance(LeaveBucket.BANCA_ORE, 2026)
    assert cash_balance.residual_twelfths == 0
    assert bank_balance.residual_twelfths == 24
