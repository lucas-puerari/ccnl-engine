"""University CCNL 2008 art. 60 c. 1, p. 46: the worker's voucher share."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-aran")


def _pay(
    days: int | None, cost: Decimal | None, standard: Decimal | None
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="universita-aran",
                level_code="FUNZIONARIO",
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                meal_voucher_count=days,
                meal_voucher_cost=cost,
                standard_meal_cost=standard,
            ),
        )
    )


def test_employee_share_of_excess_cost_only() -> None:
    """Art. 60(1), p. 46: 3 vouchers at EUR 10 above EUR 4 cost EUR 6.

    (10 - 4) / 3 = EUR 2 per voucher. Both costs are employer facts.
    """
    baseline = _pay(0, Decimal(10), Decimal(4))
    paid = _pay(3, Decimal(10), Decimal(4))
    assert baseline.period_net - paid.period_net == Decimal("6.00")
    assert paid.period_gross == baseline.period_gross
    assert any(
        i.item_id.startswith("meal_contribution_") and i.amount == Decimal("6.00")
        for i in paid.pay_items
    )


def test_worker_favourable_rounding_and_no_charge_below_standard() -> None:
    """Art. 60(1), p. 46: EUR 7 excess costs EUR 2.33 per voucher, not 2.34."""
    baseline = _pay(0, Decimal(11), Decimal(4))
    paid = _pay(3, Decimal(11), Decimal(4))
    cheaper = _pay(3, Decimal(4), Decimal(5))
    assert baseline.period_net - paid.period_net == Decimal("6.99")
    assert baseline.period_net == cheaper.period_net


def test_no_vouchers_never_require_costs() -> None:
    """Art. 60(1), p. 46: zero vouchers yield EUR 0 worker contribution."""
    omitted = _pay(None, None, None)
    zero = _pay(0, None, None)
    assert omitted.period_net == zero.period_net
    assert not any(i.code == "meal_contribution_fact_unknown" for i in omitted.issues)
    assert not any(i.code == "meal_contribution_fact_unknown" for i in zero.issues)


def test_missing_employer_cost_is_not_guessed() -> None:
    """Art. 60(1), p. 46: cost above the standard is an employer fact."""
    result = _pay(3, None, Decimal(4))
    assert any(i.code == "meal_contribution_fact_unknown" for i in result.issues)
    assert not any(i.item_id.startswith("meal_contribution_") for i in result.pay_items)
