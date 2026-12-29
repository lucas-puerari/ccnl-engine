"""University CCNL 2024 art. 81 c. 3(t), p. 97: annual project cap."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-aran")


def _pay(
    amount: Decimal,
    *,
    prior: Decimal | None = Decimal(0),
    annual: Decimal | None = Decimal(20000),
    project: bool = True,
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
                events=(BonusEvent(date(2026, 3, 15), amount, project_pay=project),),
                project_annual_tabular=annual,
                project_paid_ytd=prior,
            ),
        )
    )


def test_annual_cap_stops_excess_payment() -> None:
    """Art. 81(3)(t) p. 97: 15% x EUR 20,000 = EUR 3,000.

    EUR 2,500 paid earlier leaves EUR 500 of a EUR 800 project event;
    EUR 300 is not paid and an above-cap notice identifies the rule.
    """
    baseline = _pay(Decimal(0))
    paid = _pay(Decimal(800), prior=Decimal(2500))
    assert paid.period_gross - baseline.period_gross == Decimal(500)
    assert any(i.code == "project_pay_above_cap" for i in paid.issues)


def test_project_cap_exact_boundary_and_unrelated_bonus() -> None:
    """Art. 81(3)(t) p. 97: exact remaining EUR 500 is paid in full."""
    baseline = _pay(Decimal(0))
    within = _pay(Decimal(500), prior=Decimal(2500))
    ordinary = _pay(Decimal(800), prior=Decimal(3000), project=False)
    assert within.period_gross - baseline.period_gross == Decimal(500)
    assert ordinary.period_gross - baseline.period_gross == Decimal(800)


def test_unknown_year_to_date_does_not_pay_an_unchecked_project() -> None:
    """Art. 81(3)(t) p. 97: past project payments are a caller fact."""
    baseline = _pay(Decimal(0))
    unchecked = _pay(Decimal(800), prior=None)
    assert unchecked.period_gross == baseline.period_gross
    assert any(i.code == "project_cap_fact_unknown" for i in unchecked.issues)
