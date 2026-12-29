"""Renewal art. 22(2-3), signed PDF p. 46, CNEL 173022.

From 2023 the worker contributes EUR 10 annually from the thirteenth,
and the employer matches EUR 10 for each participating worker. A worker
can withdraw consent at any time. December bears no more than one instalment.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def _fund(
    month: int, opt_ins: frozenset[str] | None = None, *, thirteenth: bool = False
) -> list[Decimal]:
    result = ENGINE.calculate_period(
        PeriodInput(
            run=(
                PayrollRun.thirteenth(2026, month)
                if thirteenth
                else PayrollRun.regular(2026, month)
            ),
            payment_date=date(2026, month, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                fund_opt_ins=opt_ins,
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    return sorted(
        item.amount for item in result.pay_items if "prosolidar" in item.item_id
    )


def test_annual_match_is_withheld_only_in_december_unless_worker_opts_out() -> None:
    """EUR 10 worker plus EUR 10 employer; explicit withdrawal pays zero."""
    assert _fund(11) == []
    assert _fund(12) == []
    assert _fund(12, thirteenth=True) == [Decimal("10.00"), Decimal("10.00")]
    assert _fund(12, frozenset(), thirteenth=True) == []
