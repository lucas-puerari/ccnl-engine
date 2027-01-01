"""The INAIL position of a run: a rate, a premium ruled out, or a missing rate.

Agenti immobiliari FIAIP IV and operai agricoli Area2, March 2026, and a
domestic convivente of September 2026.  A missing rate is a ``missing_fact``
blocker on the employer cost only; a position ruled out, by the employer or
by the domestic contribution that holds the INAIL share (INPS circ. 9/2026
par. 3), is a final decision without a premium.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.assurance.rules import assess
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.capability.trace.models import TraceState
from italian_payroll_engine.capability.trace.services import build_traces
from italian_payroll_engine.contribution.inail.services import INAIL_RATE_UNKNOWN
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EngineMode,
    InailCoverage,
)
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.results import BlockerCode, ResultTotal

_COST = frozenset({ResultTotal.EMPLOYER_COST})


def test_the_issue_of_a_missing_rate() -> None:
    """Incomplete, about the fact inail_rate, on the employer cost only."""
    issue = INAIL_RATE_UNKNOWN

    assert issue.code == "inail_rate_unknown"
    assert issue.capability == "inail"
    assert issue.fact == "inail_rate"
    assert issue.cause is IssueCause.FACT
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert issue.totals == _COST
    assert "EmployerProfile.inail_rate" in issue.message
    assert "InailCoverage.NOT_APPLICABLE" in issue.message


def test_a_string_names_the_coverage_member() -> None:
    """The JSON value is read as the member; a rate stays a rate."""
    named = EmployerProfile(headcount=Headcount(1), inail_rate="not_applicable")  # type: ignore[arg-type]
    rated = EmployerProfile(headcount=Headcount(1), inail_rate=Decimal("9.5"))
    unstated = EmployerProfile(headcount=Headcount(1))

    assert named.inail_rate is InailCoverage.NOT_APPLICABLE
    assert rated.inail_rate == Decimal("9.5")
    assert unstated.inail_rate is None


@pytest.mark.parametrize("rate", ["exempt", 9.5, Decimal(-1)])
def test_anything_else_is_rejected(rate: object) -> None:
    """Neither a member nor a non-negative Decimal: an input error on the field."""
    with pytest.raises(InvalidInputError) as error:
        EmployerProfile(headcount=Headcount(1), inail_rate=rate)  # type: ignore[arg-type]
    assert error.value.field == "EmployerProfile.inail_rate"


@pytest.mark.parametrize(
    "reason", ["inail_not_applicable", "inail_in_domestic_contribution"]
)
def test_a_ruled_out_position_traces_inail_as_not_applicable(reason: str) -> None:
    """Both reasons leave the capability not applicable, not computed."""
    decision = CalculationDecision(
        capability="inail",
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="dpr-1124-1965-art29",
        rule_version="2026",
    )
    states = {t.feature: t.state for t in build_traces((decision,), frozenset())}

    assert states["inail"] is TraceState.NOT_APPLICABLE


def test_an_issue_without_a_total_is_rejected() -> None:
    """An issue leaves at least one total unreliable."""
    with pytest.raises(ValueError, match="at least one total"):
        CalculationIssue(
            code="x",
            message="m",
            status=CalculationStatus.INCOMPLETE,
            cause=IssueCause.CONDITION,
            totals=frozenset(),
        )


@pytest.mark.parametrize(
    ("cause", "code", "detail"),
    [
        (IssueCause.RULE, BlockerCode.MISSING_RULE, "employer_only"),
        (IssueCause.CONDITION, BlockerCode.CALCULATION_ISSUE, "employer_only"),
    ],
)
def test_every_kind_of_issue_carries_its_totals(
    cause: IssueCause, code: BlockerCode, detail: str
) -> None:
    """The blocker of an issue leaves only the totals the issue names."""
    issue = CalculationIssue(
        code="employer_only",
        message="m",
        status=CalculationStatus.INCOMPLETE,
        capability="inail",
        cause=cause,
        totals=_COST,
    )
    assurance = assess(
        (issue,),
        (),
        CapabilityReport(
            catalog_year=2026,
            gaps=(),
            rule_sources={"irpef": ProvenanceStatus.DERIVED},
        ),
        (),
        EngineMode.SIMULATION,
        date(2026, 3, 27),
    )

    assert [(b.code, b.detail, b.totals) for b in assurance.blockers] == [
        (code, detail, _COST)
    ]
    assert assurance.is_net_pay_payable
    assert not assurance.is_employer_cost_complete
