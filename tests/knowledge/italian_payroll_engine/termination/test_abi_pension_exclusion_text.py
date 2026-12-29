"""Appendix 5, signed coordinated PDF p. 362: firm pension funding is not TFR pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import BilateralFundEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def test_employer_pension_funding_does_not_increase_the_tfr_base() -> None:
    """Appendix 5: EUR 100 to the fund adds EUR 0 to TFR, not EUR 7.41.

    At 3A1 the ordinary monthly TFR is 2742.34 / 13.5 - 2742.34 *
    0.005 = EUR 189.43; 100 / 13.5 = EUR 7.41 would be wrong.
    The company supplies the contribution amount, not an unsourced rate.
    """
    employment = Employment(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        roles=frozenset(),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    contribution = BilateralFundEvent(
        date(2026, 3, 10), Decimal(0), Decimal(100), fund="company_pension"
    )
    result = regular_period(employment=employment, month=3, events=(contribution,))
    assert sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if entry.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    ) == Decimal("189.43")
    assert any(item.amount == Decimal("100.00") for item in result.pay_items)
