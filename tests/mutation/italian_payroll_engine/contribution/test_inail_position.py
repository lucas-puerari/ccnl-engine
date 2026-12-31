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
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    EngineMode,
    InailCoverage,
    Permanent,
    WeeklyHours,
)
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.results import BlockerCode, ResultTotal
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_ENGINE = PayrollEngine.bundled()
_COST = frozenset({ResultTotal.EMPLOYER_COST})
_NOT_APPLICABLE = InailCoverage.NOT_APPLICABLE


def _run(
    ccnl_id: str,
    level: str,
    rate: Decimal | InailCoverage | str | None,
    category: WorkerCategory | None = None,
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                seniority=new_hire(2023),
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2023, 3, 1)),
                weekly_hours=WeeklyHours(Decimal(40)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                category=category,
            ),
            employer=EmployerProfile(headcount=Headcount(20), inail_rate=rate),  # type: ignore[arg-type]
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005"),
        )
    )


def _agent(rate: Decimal | InailCoverage | str | None) -> PeriodResult:
    return _run("agenti-immobiliari-fiaip", "IV", rate)


def _domestic(rate: Decimal | InailCoverage | None) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=9),
            payment_date=date(2026, 9, 30),
            employment=Employment(
                ccnl_id="lavoro-domestico-convivente",
                level_code="A",
                seniority=new_hire(),
                weekly_hours=WeeklyHours(Decimal(40)),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(1), inail_rate=rate),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(173)),
                regione="IT-45",
                comune_belfiore="F257",
            ),
        )
    )


def _inail(result: PeriodResult) -> list[CalculationDecision]:
    return [d for d in result.decisions if d.capability == "inail"]


def _inail_blockers(result: PeriodResult) -> list[tuple[BlockerCode, str, object]]:
    return [
        (b.code, b.detail, b.totals) for b in result.blockers if b.feature == "inail"
    ]


def _premium(result: PeriodResult) -> list[Decimal]:
    return [e.amount for e in result.ledger_entries if e.entry_id.startswith("inail_")]


def test_a_missing_rate_is_an_issue_on_the_employer_cost() -> None:
    """No rate and no sector rate: no premium, the issue and its blocker."""
    result = _agent(None)

    assert _inail(result) == []
    assert _premium(result) == []
    assert INAIL_RATE_UNKNOWN in result.issues
    assert _inail_blockers(result) == [(BlockerCode.MISSING_FACT, "inail_rate", _COST)]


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


@pytest.mark.parametrize(
    "rate",
    [_NOT_APPLICABLE, "not_applicable", InailCoverage.STATE_MANAGED, "state_managed"],
)
def test_the_stated_coverage_rules_the_premium_out(rate: InailCoverage | str) -> None:
    """A final decision without an amount, no premium, no issue, no blocker."""
    result = _agent(rate)

    (decision,) = _inail(result)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "inail_not_applicable"
    assert decision.rule == "dpr-1124-1965-art29"
    assert decision.rule_version == "2026"
    assert dict(decision.inputs) == {"inail_position": str(rate)}
    assert decision.amount is None
    assert _premium(result) == []
    assert INAIL_RATE_UNKNOWN not in result.issues
    assert _inail_blockers(result) == []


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
    ("category", "rate", "reasons", "blocked"),
    [
        (WorkerCategory.OPERAIO, None, ["inail_premium_accrued"], False),
        (WorkerCategory.OPERAIO, _NOT_APPLICABLE, ["inail_not_applicable"], False),
        (None, None, [], True),
    ],
    ids=["sector-rate", "not-applicable-prevails", "no-category"],
)
def test_the_sector_rate_and_the_stated_position(
    category: WorkerCategory | None,
    rate: InailCoverage | None,
    reasons: list[str],
    blocked: bool,
) -> None:
    """The sector rate fills a missing rate; a stated position prevails."""
    result = _run("operai-agricoli-florovivaisti", "Area2", rate, category)

    assert [d.reason_code for d in _inail(result)] == reasons
    assert (INAIL_RATE_UNKNOWN in result.issues) is blocked


@pytest.mark.parametrize("rate", [None, Decimal("9.5"), _NOT_APPLICABLE])
def test_the_domestic_contribution_holds_the_inail_share(
    rate: Decimal | InailCoverage | None,
) -> None:
    """A domestic run accrues no premium of its own, whatever is stated."""
    result = _domestic(rate)

    (decision,) = _inail(result)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "inail_in_domestic_contribution"
    assert dict(decision.inputs) == {"inail_position": "domestic"}
    assert decision.rule_version == "2026"
    assert _premium(result) == []
    assert INAIL_RATE_UNKNOWN not in result.issues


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
