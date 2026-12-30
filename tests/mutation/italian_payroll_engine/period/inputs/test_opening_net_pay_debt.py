"""Importing a net pay debt into the existing opening state."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent


@pytest.fixture
def request_without_debt() -> PeriodInput:
    """Set up a debt-free input.

    Returns:
        A regular payroll input without an explicit opening debt.
    """
    return PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 27),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="7", contract_type=Permanent()
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
    )


def test_opening_amount_is_applied_once(request_without_debt: PeriodInput) -> None:
    """The request uses the imported balance, without modifying its input state."""
    original = request_without_debt
    assert original._opening_with_debt() is original.opening_state
    supplied = replace(original, opening_net_pay_debt=Decimal("20.15"))
    imported = supplied._opening_with_debt()
    assert imported.cash.obligations.net_pay_debt == Decimal("20.15")
    assert supplied.opening_state.cash.obligations.net_pay_debt == 0
    assert supplied.calculation_request().opening_state == imported
    assert replace(original, opening_state=imported)._opening_with_debt() is imported
    with pytest.raises(InvalidInputError, match="already carries payroll debt"):
        replace(supplied, opening_state=imported)


@pytest.mark.parametrize(
    "amount", [Decimal("-0.01"), Decimal("Infinity"), Decimal("NaN"), 1]
)
def test_invalid_opening_amount_is_rejected(
    request_without_debt: PeriodInput, amount: object
) -> None:
    """A caller must supply a finite non-negative Decimal."""
    with pytest.raises(InvalidInputError, match="net_pay_debt"):
        replace(request_without_debt, opening_net_pay_debt=cast("Decimal", amount))


def test_debt_survives_tax_year_rollover(request_without_debt: PeriodInput) -> None:
    """A fiscal reset does not clear an employment obligation."""
    engine = PayrollEngine.bundled()
    result = engine.calculate_period(
        replace(
            request_without_debt,
            opening_net_pay_debt=Decimal("10000.00"),
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 27),
            planned_payments=(),
        )
    )
    rolled = engine.close_tax_year(result.closing_state)
    assert result.net_pay_debt > 0
    assert rolled.cash.obligations.net_pay_debt == result.net_pay_debt
