"""Signed university agreement 2008 art. 84 c. 6, p. 60."""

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


def _pay(*, abroad: bool, iis: Decimal | None = None) -> PeriodResult:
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
            facts=PeriodFacts(foreign_service=abroad, foreign_iis_monthly=iis),
        )
    )


def test_foreign_salary_reduces_cash_and_tax_only() -> None:
    """Art. 84(6), pp. 60-61: EUR 120 IIS is unpaid, but pensionable.

    March: 2476.74 - 120 = 2356.74 cash, 2356.74 - 226.62 INPS =
    2130.12 taxable. The 2026 tax computation charges 243.93 IRPEF;
    net = 2356.74 - 226.62 - 243.93 = 1886.19. TFR remains 183.46.
    """
    home = _pay(abroad=False)
    away = _pay(abroad=True, iis=Decimal("120.00"))
    assert away.period_gross == home.period_gross - Decimal("120.00")
    assert away.closing_state.cash.earnings.taxable == Decimal("2130.12")
    assert away.contribution_breakdown == home.contribution_breakdown
    assert away.contribution_breakdown.components[0].base == Decimal("2476.74")
    assert away.tax_computation.ordinary_tax == Decimal("243.93")
    assert away.period_net == Decimal("1886.19")
    assert [i.amount for i in away.pay_items if i.item_id.startswith("tfr_")] == [
        Decimal("183.46")
    ]
    assert not any(
        i.item_id.startswith("foreign_salary_deduction_") for i in away.pay_items
    )


def test_foreign_salary_missing_personal_amount_is_not_guessed() -> None:
    """Art. 84(6), p. 60: the historic personal amount is not a table rate."""
    away = _pay(abroad=True)
    assert any(issue.code == "foreign_iis_unknown" for issue in away.issues)
    assert away.period_gross == _pay(abroad=False).period_gross
