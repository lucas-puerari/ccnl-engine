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
from italian_payroll_engine.contribution.inail.services import INAIL_RATE_UNKNOWN
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    InailCoverage,
    Permanent,
    WeeklyHours,
)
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
