"""Eligibility and valuation of the notice for increments kept on a move."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.seniority.models import StepStart
from italian_payroll_engine.seniority.promotion.services import (
    _earlier_nomination_notice,
    _kept_from_higher_level,
    seniority_issues,
)
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_BUS = "noleggio-autobus-conducente-anav"


def _moved(start: date, former_level: str) -> SeniorityFact:
    """Return recognised service with a move on 1 April 2024.

    Returns:
        The fact counting service from ``start`` at the level left.
    """
    return replace(
        SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
        promotion=SeniorityPromotion(date(2024, 4, 1), former_level),
    )


@pytest.mark.parametrize(
    ("anniversary", "comparison"),
    [
        (15, "51.96 a month full time and not 50.70"),
        (16, "26.61 a month full time and not 25.35"),
    ],
)
def test_biennium_counts_in_march_only_with_more_than_fifteen_days_left(
    anniversary: int, comparison: str
) -> None:
    """ANAV art. 47: 16 days left pays the second increment, 15 does not.

    C3's increment stays at 26.61; another at C4 adds 25.35, for 51.96
    instead of two at C4 (50.70). Without the second only 26.61 vs 25.35.
    """
    ctx = run_context(_BUS, "C4", seniority=_moved(date(2022, 3, anniversary), "C3"))
    provenance = ctx.contract.ccnl.parameters.seniority_increments.provenance
    assert provenance is not None

    issue = _kept_from_higher_level(ctx)

    assert issue is not None
    assert comparison in issue.message
    assert issue.source == provenance.location


@pytest.mark.parametrize(
    ("category", "comparison"),
    [
        (WorkerCategory.IMPIEGATO, "95.22 a month full time and not 80.03"),
        (WorkerCategory.OPERAIO, None),
    ],
)
def test_multiservizi_keeps_only_clerks_increments(
    category: WorkerCategory, comparison: str | None
) -> None:
    """Art. 22: a clerk's first step uses the level-6 table, not level 5.

    The clerk's biennium ends in January 2026 on rates of 95.22 and 80.03;
    the promotion compares those amounts. Use four years of service for
    the operaio so that the level's quota is already payable.
    """
    start = date(2024 if category is WorkerCategory.IMPIEGATO else 2022, 1, 1)
    fact = replace(
        _moved(start, "6"), promotion=SeniorityPromotion(date(2026, 2, 1), "6")
    )
    ctx = run_context("multiservizi-anip", "5", category=category, seniority=fact)

    issue = _kept_from_higher_level(ctx)

    if comparison is None:
        assert issue is None
    else:
        assert issue is not None
        assert comparison in issue.message


@pytest.mark.parametrize(
    ("hired", "earlier", "notice", "step"),
    [
        (date(2010, 1, 1), None, True, "438.44"),
        (date(2010, 1, 1), date(2022, 3, 15), False, "109.61"),
        (date(1995, 7, 1), None, False, "767.27"),
        (date(1995, 7, 2), None, True, "767.27"),
    ],
)
def test_qd4_asks_for_an_unstated_qd3_nomination(
    hired: date, earlier: date | None, notice: bool, step: str
) -> None:
    """The hire clock is used only when there is no recorded restart."""
    previous = None if earlier is None else SeniorityPromotion(earlier, "QD2")
    fact = replace(
        SeniorityFact(
            0, hired, SenioritySource.EMPLOYER_RECORDS, apprenticeship_months=0
        ),
        promotion=SeniorityPromotion(date(2026, 3, 31), "QD3", earlier=previous),
    )
    ctx = run_context(
        "bancari-abi", "QD4", seniority=fact, employment_period=EmploymentPeriod(hired)
    )
    issues = seniority_issues(ctx)
    assert ctx.chain.seniority == Decimal(step)
    if notice:
        (issue,) = issues
        assert issue.code == "earlier_nomination_assumed_absent"
        assert issue.fact == "seniority"
        assert "SeniorityPromotion.earlier" in issue.message
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.blocks is False
        assert issue.capability == "seniority"
        assert issue.source is not None
        assert issue.source.page == "86, 227, 249"
        assert "hired at QD3" in issue.message
    else:
        assert issues == ()


@pytest.mark.parametrize(
    ("effective", "raised"), [(date(2026, 3, 31), True), (date(2026, 4, 1), False)]
)
def test_earlier_nomination_notice_starts_in_the_passage_month(
    effective: date, raised: bool
) -> None:
    """A future passage cannot affect this month's clock."""
    hired = date(2022, 3, 15)
    fact = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        promotion=SeniorityPromotion(effective, "QD3"),
    )
    ctx = run_context(
        "bancari-abi", "QD4", seniority=fact, employment_period=EmploymentPeriod(hired)
    )
    ccnl = ctx.contract.ccnl
    rules = ccnl.parameters.seniority_increments.model_copy(update={"provenance": None})
    changed = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"seniority_increments": rules}
            )
        }
    )
    issue = _earlier_nomination_notice(
        replace(ctx, contract=replace(ctx.contract, ccnl=changed))
    )
    assert (issue is not None) is raised
    if issue is not None:
        assert issue.source is None


class _TestAgreement(BundledKnowledgeRepository):
    """Supply the test agreement alongside the bundled yearly rules."""

    def __init__(self, agreement: CCNL) -> None:
        self.agreement = agreement

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load the agreement for the requested identifier.

        Returns:
            The test agreement for its own identifier, otherwise the bundled one.
        """
        if ccnl_id == _BUS:
            return self.agreement
        return super().load_ccnl(ccnl_id)


def _with_bus_rules(ctx: RunContext, **updates: object) -> RunContext:
    """Apply alternative seniority clauses to the bus agreement.

    Returns:
        The same request's context built against the amended agreement.
    """
    ccnl = load_ccnl(_BUS)
    parameters = ccnl.parameters
    agreement = ccnl.model_copy(
        update={
            "parameters": parameters.model_copy(
                update={
                    "seniority_increments": parameters.seniority_increments.model_copy(
                        update=updates
                    )
                }
            )
        }
    )
    return build_context(ctx.request, _TestAgreement(agreement), bundled_policies())


def test_notice_uses_the_workers_role_amount() -> None:
    """The role substitutes 30.36 for C3's step; C4's remains 25.35."""
    role = "special_duties"
    ctx = run_context(
        _BUS, "C4", seniority=_moved(date(2022, 3, 16), "C3"), roles=frozenset({role})
    )
    amounts = ctx.contract.ccnl.parameters.seniority_increments.amount_by_level
    ctx = _with_bus_rules(
        ctx, amount_by_level_by_role={role: {"C3": amounts["B1"]}}, provenance=None
    )

    issue = _kept_from_higher_level(ctx)

    assert issue is not None
    assert "30.36 a month full time and not 25.35" in issue.message
    assert issue.source is None


@pytest.mark.parametrize("reason", ["equal-rate", "earned", "no-clause", "no-pay"])
def test_no_notice_when_no_higher_increment_is_kept(reason: str) -> None:
    """Equal rates, stated earnings, no clause or no payable step need no notice."""
    fact = _moved(date(2022, 3, 16), "A1" if reason == "equal-rate" else "C3")
    if reason == "earned":
        fact = replace(fact, earned=EarnedIncrements(1, Decimal("27.00")))
    term = date(2026, 12, 31)
    ctx = run_context(
        _BUS,
        "Q1" if reason == "equal-rate" else "C4",
        seniority=fact,
        contract_type=FixedTerm(term_ends_on=term)
        if reason == "no-pay"
        else Permanent(),
        employment_period=EmploymentPeriod(date(2022, 3, 16), term)
        if reason == "no-pay"
        else None,
    )
    if reason == "no-clause":
        ctx = _with_bus_rules(ctx, on_promotion=None)
    if reason == "no-pay":
        ctx = _with_bus_rules(ctx, permanent_only=True)

    assert _kept_from_higher_level(ctx) is None


@pytest.mark.parametrize(
    ("category", "ended", "comparison"),
    [
        (WorkerCategory.OPERAIO, None, "51.96 a month full time and not 50.70"),
        (WorkerCategory.OPERAIO, 14, "26.61 a month full time and not 25.35"),
        (WorkerCategory.OPERAIO, 15, "51.96 a month full time and not 50.70"),
        (WorkerCategory.IMPIEGATO, None, "26.61 a month full time and not 25.35"),
    ],
    ids=["whole-month", "left-the-day-before", "left-on-the-day", "own-timing"],
)
def test_the_notice_reads_the_step_clock_of_the_worker(
    category: WorkerCategory, ended: int | None, comparison: str
) -> None:
    """Service from 15 March 2022: the 48th month counts in March 2026.

    Not for who leaves before the 15th, nor for a category still paid from
    the next month (47 months on 1 March).
    """
    hired = date(2022, 3, 15)
    ctx = run_context(
        _BUS,
        "C4",
        category=category,
        seniority=_moved(hired, "C3"),
        employment_period=EmploymentPeriod(
            hired, None if ended is None else date(2026, 3, ended)
        ),
    )
    timing = StepStart(
        default="same_month", by_category={WorkerCategory.IMPIEGATO: "next_month"}
    )
    ctx = _with_bus_rules(ctx, step_start=timing)

    issue = _kept_from_higher_level(ctx)

    assert issue is not None
    assert comparison in issue.message
