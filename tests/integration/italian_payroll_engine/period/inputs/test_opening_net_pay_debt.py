"""Importing a net pay debt into the opening state."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.balance.opening.rules import _carries_nothing
from italian_payroll_engine.inputs import OpeningBalances, Permanent


def test_debt_survives_tax_year_rollover() -> None:
    """A fiscal reset does not clear an employment obligation."""
    engine = PayrollEngine.bundled()
    imported = engine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
            net_pay_debt=Decimal("10000.00"),
        )
    )
    assert not _carries_nothing(imported)
    unbound = replace(imported, cash=replace(imported.cash, tax_year=None))
    assert _carries_nothing(unbound)
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="7",
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=imported,
            planned_payments=(),
        )
    )
    rolled = engine.close_tax_year(result.closing_state)
    assert not _carries_nothing(rolled)
    assert result.net_pay_debt > 0
    assert rolled.cash.obligations.net_pay_debt == result.net_pay_debt
