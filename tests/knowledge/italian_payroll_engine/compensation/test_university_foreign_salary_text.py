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


def test_foreign_salary_withholding_preserves_pensionable_gross() -> None:
    """Art. 84(6), p. 60: personal IIS EUR 120 is removed from net, not INPS base.

    EUR 120 is a caller fact, not a contractual rate. The monthly metropolitan
    salary and pensionable salary remain unchanged when the worker goes abroad.
    """
    home = _pay(abroad=False)
    away = _pay(abroad=True, iis=Decimal("120.00"))
    assert away.period_gross == home.period_gross
    assert away.contribution_breakdown == home.contribution_breakdown
    assert away.period_net == home.period_net - Decimal("120.00")
    assert any(
        item.item_id.startswith("foreign_salary_deduction_")
        and item.amount == Decimal("120.00")
        for item in away.pay_items
    )


def test_foreign_salary_missing_personal_amount_is_not_guessed() -> None:
    """Art. 84(6), p. 60: the historic personal amount is not a table rate."""
    away = _pay(abroad=True)
    assert any(issue.code == "foreign_iis_unknown" for issue in away.issues)
    assert not any(
        i.item_id.startswith("foreign_salary_deduction_") for i in away.pay_items
    )
