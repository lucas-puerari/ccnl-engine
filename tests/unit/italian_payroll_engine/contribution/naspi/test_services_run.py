"""The NASpI surcharge on the employer decision and the issue of a missing fact."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.contribution.naspi.services import (
    ISSUE_CODE,
    naspi_issue,
    with_naspi,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.employment.inputs import Permanent
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(**contract: Any) -> RunContext:  # noqa: ANN401
    kind = FixedTerm(**contract) if contract else Permanent()
    return run_context(category=WorkerCategory.OPERAIO, contract_type=kind)


def _employer() -> CalculationDecision:
    return CalculationDecision(
        capability="inps_employer",
        status=CalculationStatus.FINAL,
        reason_code="rates_applied",
        rule="inps",
        rule_version="2026",
        inputs={"base": Decimal(2000)},
        amount=Decimal(600),
    )


def test_a_permanent_contract_has_no_surcharge_to_record() -> None:
    """The decision is as it was and nothing is missing."""
    ctx, employer = _ctx(), _employer()

    assert with_naspi(ctx, employer) is employer
    assert naspi_issue(ctx) is None


def test_a_stated_fixed_term_records_its_rate_and_keeps_the_amount() -> None:
    """1.4% and 0.5 points for each of two renewals: 2.4%."""
    ctx = _ctx(renewals=2, naspi_exclusion=NaspiExclusion.NONE)

    decision = with_naspi(ctx, _employer())

    assert decision.inputs == {
        "base": Decimal(2000),
        "naspi_surcharge": "charged",
        "naspi_surcharge_rate": Decimal("0.024"),
        "naspi_renewals": Decimal(2),
    }
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal(600)
    assert naspi_issue(ctx) is None


@pytest.mark.parametrize(
    ("contract", "fact"),
    [
        ({"renewals": 0}, "naspi_exclusion"),
        ({"naspi_exclusion": NaspiExclusion.NONE}, "renewals"),
    ],
)
def test_a_missing_fact_leaves_the_employer_amount_open(
    contract: dict[str, Any], fact: str
) -> None:
    """The surcharge shown is the 1.4% of a first contract with no exclusion."""
    ctx = _ctx(**contract)

    decision = with_naspi(ctx, _employer())
    issue = naspi_issue(ctx)

    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.amount is None
    assert decision.inputs["naspi_surcharge_rate"] == Decimal("0.014")
    assert issue is not None
    assert issue.code == ISSUE_CODE
    assert issue.capability == "inps_employer"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == fact
    assert issue.source == (
        ctx.contract.year_rules.fixed_term_additional_rate_provenance.location  # type: ignore[union-attr]
    )
    assert issue.message == (
        "inps_employer: the NASpI surcharge of a fixed-term contract "
        "(L. 92/2012 art. 2 c. 28-29) depends on a fact the request does not "
        f"state ({fact}); the amounts shown charge it as for a contract with "
        "no exclusion and no renewal"
    )
