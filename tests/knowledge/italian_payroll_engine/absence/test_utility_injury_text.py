"""Ordinary recognized injury under ANIA Art. 44 and Gas-acqua Art. 32."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision


def _injury(agreement: str, level: str) -> CalculationDecision:
    """Read the injury payment for an unstated week.

    Returns:
        The decision for three waiting days and one insured day.
    """
    (decision,) = [
        d
        for d in _injury_run(agreement, level, None).decisions
        if d.capability == "workplace_injury"
    ]
    return decision


def _injury_run(agreement: str, level: str, days: int | None) -> PeriodResult:
    """Run July payroll for an injury starting on Monday the 6th.

    Returns:
        The July payroll result.
    """
    return regular_period(
        employment=Employment(
            ccnl_id=agreement,
            level_code=level,
            full_time_week_days=days,
            seniority=new_hire(2026),
            roles=frozenset(),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        month=7,
        events=(WorkInjuryEvent(date(2026, 7, 6), date(2026, 7, 10)),),
    )


@pytest.mark.census("assicurazioni-ania")
def test_ania_full_pay_without_advance() -> None:
    """EUR 2,170.82 / 26; INAIL uses /160 x 40/6 x 14/12 x 60%."""
    paid = _injury("assicurazioni-ania", "L4").inputs
    assert paid["carenza"] == Decimal("250.48")  # Three full quotas, was 150.29.
    assert paid["indemnity"] == Decimal("63.32")
    assert paid["integration"] == Decimal("20.17")  # 83.49 less 63.32, was zero.
    assert paid["indemnity_advanced"] == "no"


@pytest.mark.census("gas-acqua-utilitalia")
@pytest.mark.parametrize(
    ("days", "waiting", "top_up"),
    [(5, "340.52", "56.76"), (6, "283.77", "37.84"), (None, "283.77", "37.84")],
    ids=["five-days", "six-days", "unstated"],
)
def test_gas_full_pay_with_advance(days: int | None, waiting: str, top_up: str) -> None:
    """EUR 2,494.19 /167 x 38/5 or 38/6; INAIL uses 38/6 x 14/12 x 60%."""
    result = _injury_run("gas-acqua-utilitalia", "5", days)
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    paid = decision.inputs
    assert paid["carenza"] == Decimal(waiting)
    assert paid["indemnity"] == Decimal("56.75")
    assert paid["integration"] == Decimal(top_up)
    assert paid["indemnity_advanced"] == "yes"
    notices = [
        i for i in result.issues if i.code == "workplace_injury_week_days_assumed"
    ]
    assert [i.blocks for i in notices] == ([False] if days is None else [])
