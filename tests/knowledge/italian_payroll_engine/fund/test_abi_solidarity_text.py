"""Signed coordinated ABI annex 10 art. 6 c. 1(a), PDF p. 321."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import BilateralFundEvent
from italian_payroll_engine.ledger.models import AccountKind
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


def test_extraordinary_contributions_use_the_committee_amounts() -> None:
    """Signed Annex 10 art. 6 cc. 3, 3-bis, p. 322: entire certified costs.

    Illustrative determinations: cheque and associated contributions EUR 250,
    generational part-time EUR 125. Employer posts EUR 375, employee EUR 0.
    """
    day = date(2026, 3, 10)
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        BilateralFundEvent(
            event_date=day,
            fund="credit_extraordinary_cheque",
            employee_amount=Decimal(0),
            employer_amount=Decimal(250),
        ),
        BilateralFundEvent(
            event_date=day,
            fund="credit_generational_part_time",
            employee_amount=Decimal(0),
            employer_amount=Decimal(125),
        ),
    )
    assert [
        entry.amount
        for entry in result.ledger_entries
        if entry.account is AccountKind.BILATERAL_FUND_EMPLOYER
    ] == [Decimal(250), Decimal(125)]
    assert all(
        entry.amount == 0
        for entry in result.ledger_entries
        if entry.account is AccountKind.BILATERAL_FUND_EMPLOYEE
    )
    assert result.period_gross == Decimal("2742.34")
