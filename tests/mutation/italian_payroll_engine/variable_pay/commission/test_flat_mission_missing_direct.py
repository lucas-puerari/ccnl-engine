"""Direct ACRI thirteenth calculation when the flat mission is unstated."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.commission.rules import extra_month_commission

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def test_facts_without_flat_missions_keep_only_the_average() -> None:
    """The optional 40% ACRI mission share adds nothing when unstated."""
    ccnl = load_ccnl("bancari-abi")
    facts = CommissionFacts(twelve_month_average=Decimal(12))
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            level_code="3A1",
            roles=frozenset({"acri_1999"}),
            commission=facts,
            events=(),
        ),
    )
    assert extra_month_commission(ccnl, request, "thirteenth") == Decimal(12)
