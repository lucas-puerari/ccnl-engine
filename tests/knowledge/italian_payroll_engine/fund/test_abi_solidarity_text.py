"""Signed coordinated ABI annex 10 art. 6 c. 1(a), PDF p. 321."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def _shares() -> dict[str, Decimal]:
    result = _run("3A1", PayrollRun.regular(2026, 3), hired=date(2026, 3, 1))
    return {part.name: part.amount for part in result.contribution_breakdown.components}


def test_employee_one_third_of_the_credit_fund() -> None:
    """0.067% of 3A1 EUR 2,742.34 pensionable pay = EUR 1.84."""
    assert _shares()["solidarity_fund_employee"] == Decimal("1.84")


def test_employer_two_thirds_of_the_credit_fund() -> None:
    """0.133% of 3A1 EUR 2,742.34 pensionable pay = EUR 3.65."""
    assert _shares()["solidarity_fund_employer"] == Decimal("3.65")
