"""A non-withholding employer posts no tax and caps net at gross plus TFR."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.agent.validators import (
    check_non_agent_untaxed,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
    RunFacts,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ResultBuilder,
    ledger_entry,
)


@pytest.mark.parametrize(
    ("tfr", "net", "violated_ceiling"),
    [
        pytest.param(0, 31, 30, id="above-gross-without-tfr"),
        pytest.param(5, 35, None, id="at-gross-plus-tfr"),
        pytest.param(5, 36, 35, id="above-gross-plus-tfr"),
    ],
)
def test_net_ceiling_includes_settled_tfr(
    tfr: int, net: int, violated_ceiling: int | None
) -> None:
    """Net may reach gross of 30 plus any separately paid TFR, but not exceed it."""
    expected = (
        []
        if violated_ceiling is None
        else [
            ReconciliationViolation(
                InvariantCode.NON_AGENT_UNTAXED,
                "net above the gross of an employer that withholds no tax",
                Decimal(violated_ceiling),
                Decimal(net),
            )
        ]
    )
    entries = (
        (ledger_entry("settlement", AccountKind.TFR_SETTLEMENT, Decimal(tfr)),)
        if tfr
        else ()
    )
    result = ResultBuilder(
        period_gross=Decimal(30), period_net=Decimal(net), ledger_entries=entries
    ).build()

    assert (
        check_non_agent_untaxed(result, RunFacts(withholding_agent=False)) == expected
    )


def test_non_agent_reports_the_total_of_a_posted_tax_account() -> None:
    """Only the posted tax account violates the zero balance; 2 plus 3 is 5."""
    account = AccountKind.ORDINARY_TAX
    result = ResultBuilder(
        period_gross=Decimal(30),
        period_net=Decimal(25),
        ledger_entries=(
            ledger_entry("first_tax", account, Decimal(2)),
            ledger_entry("second_tax", account, Decimal(3)),
            ledger_entry("zero_surtax", AccountKind.SURTAX, Decimal(0)),
        ),
    ).build()

    (violation,) = check_non_agent_untaxed(result, RunFacts(withholding_agent=False))

    assert violation.invariant_id == InvariantCode.NON_AGENT_UNTAXED
    assert violation.expected == Decimal(0)
    assert violation.actual == Decimal(5)
