"""A household employer withholds no tax, so the net cannot pass the gross."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.reconciliation.agent.validators import (
    check_non_agent_untaxed,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
    RunFacts,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder


def test_a_net_above_the_gross_reports_the_ceiling_and_the_net() -> None:
    """3,000 of gross and no TFR, 3,001 of net."""
    result = ResultBuilder(period_net=Decimal(3001)).build()

    assert check_non_agent_untaxed(result, RunFacts(withholding_agent=False)) == [
        ReconciliationViolation(
            InvariantCode.NON_AGENT_UNTAXED,
            "net above the gross of an employer that withholds no tax",
            Decimal(3000),
            Decimal(3001),
        )
    ]
