"""Employer-adopted meal vouchers are not technologist wages."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import WelfareEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def _pay(days: int, cost: Decimal | None, *events: WelfareEvent) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="universita-tecnologi-aran",
                level_code="TECNOLOGO",
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=events,
                meal_voucher_count=days,
                meal_voucher_cost=cost,
                standard_meal_cost=Decimal(4),
            ),
        )
    )


def test_adopted_voucher_for_two_eligible_agile_days() -> None:
    """2008 art. 60(2),(7), p. 46: adopted 2 x EUR 7 = EUR 14.

    2026 art. 3, p. 6: agile hours count as ordinary scheduled hours.
    Adoption, eligible days and unit cost are caller facts. Neither an area
    salary allowance nor an automatic grant arises for a technologist.
    """
    plain = _pay(0, Decimal(7))
    adopted = _pay(2, Decimal(7), WelfareEvent(date(2026, 3, 10), Decimal(14)))
    assert adopted.period_employer_cost - plain.period_employer_cost == Decimal(14)
    assert adopted.period_gross == plain.period_gross


def test_share_of_voucher_cost_exceeding_standard_meal() -> None:
    """2008 art. 60(1), p. 46: (EUR 10 - EUR 4) / 3 x 3 = EUR 6.

    The worker share reduces net, never the monthly tabular gross.
    """
    baseline = _pay(0, Decimal(10))
    received = _pay(3, Decimal(10))
    assert baseline.period_net - received.period_net == Decimal("6.00")
    assert received.period_gross == baseline.period_gross
    assert any(
        i.item_id.startswith("meal_contribution_") and i.amount == Decimal("6.00")
        for i in received.pay_items
    )


def test_missing_employer_cost_is_not_invented() -> None:
    """Art. 60(1) p. 46 requires a cost above the standard, not a guess."""
    received = _pay(3, None)
    assert any(i.code == "meal_contribution_fact_unknown" for i in received.issues)
    assert not any(
        i.item_id.startswith("meal_contribution_") for i in received.pay_items
    )
