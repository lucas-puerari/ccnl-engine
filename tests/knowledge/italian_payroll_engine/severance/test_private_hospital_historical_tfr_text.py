"""Private hospital historical opening fund, Art. 73, PDF pp. 98-99."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    TerminationCause,
    TfrFundBalance,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    "rate", [None, Decimal("0.2")], ids=["gross-only", "stated-tax"]
)
def test_a_certified_pre_1982_balance_is_not_reaccrued_at_current_pay(
    rate: Decimal | None,
) -> None:
    """Two pre-1982 years at an illustrative historical equivalent of 500 each.

    The employer certifies 1,000 in the 2025 opening balance. January salary
    1,506.44 and the 125.54 thirteenth rateo accrue 1,631.98 / 13.5 less
    9.01 IVS (0.50% x 1,801: minimum ordinary base 1,511.38 plus 289.70
    extra pay), or 111.88. The balance adds 3.01 after revaluation tax,
    so gross settlement is 1,114.89.
    """
    ended = date(2026, 1, 31)
    employee = Employment(
        ccnl_id="sanita-privata-aiop-aris",
        level_code="A1",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset(),
        seniority=new_hire(1980),
        employment_period=EmploymentPeriod(
            date(1980, 6, 1), ended, TerminationCause.RESIGNATION, False
        ),
        tfr_fund=TfrFundBalance(2025, Decimal(1000), Decimal(0), Decimal(0)),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=employee,
        month=1,
        events=(TerminationTFREvent(ended, separate_tax_rate=rate),),
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_tfr" and d.reason_code == "tfr_due"
    )
    assert decision.inputs["fund"] == Decimal(1000)
    assert decision.inputs["run_quota"] == Decimal("111.88")
    assert decision.inputs["revaluation"] == Decimal("3.01")
    assert decision.amount == Decimal("1114.89")
    (inps,) = (d for d in result.decisions if d.capability == "inps_employee")
    assert inps.inputs["actual_base"] == Decimal("1796.14")
    gap = "tfr_settlement_tfr_before_2001_not_modelled"
    assert (gap in {i.code for i in result.issues}) is (rate is None)
    tax = [
        e.amount for e in result.ledger_entries if e.account is AccountKind.SEPARATE_TAX
    ]
    assert tax == ([] if rate is None else [Decimal("222.38")])
