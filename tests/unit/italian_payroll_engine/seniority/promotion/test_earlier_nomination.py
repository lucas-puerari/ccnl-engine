"""When the notice of an assumed earlier nomination must not appear.

Bancari ABI pays a step in its own month; a QD4 named from QD3 on a day of
March 2026 is asked how they reached QD3.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.seniority.models import StepStart
from italian_payroll_engine.seniority.promotion.services import (
    _earlier_nomination_notice,
    seniority_issues,
)
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2010, 1, 1)


def _named(day: date, hired: date = _HIRED) -> RunContext:
    """Return March 2026 of a QD4 named from QD3 on ``day``.

    Returns:
        The context of the run.
    """
    fact = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        promotion=SeniorityPromotion(day, "QD3"),
    )
    return run_context(
        "bancari-abi", "QD4", seniority=fact, employment_period=EmploymentPeriod(hired)
    )


def _with_rules(ctx: RunContext, **updates: object) -> RunContext:
    ccnl = ctx.contract.ccnl
    rules = ccnl.parameters.seniority_increments.model_copy(update=updates)
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": rules})
    changed = ccnl.model_copy(update={"parameters": parameters})
    return replace(ctx, contract=replace(ctx.contract, ccnl=changed))


def test_no_notice_for_a_category_that_accrues_no_increment() -> None:
    """Without increments the step clock pays nothing to ask about."""
    ctx = _with_rules(
        _named(date(2026, 3, 1)), excluded_categories=(WorkerCategory.QUADRO,)
    )
    ctx = replace(ctx, worker_category=WorkerCategory.QUADRO)

    codes = [issue.code for issue in seniority_issues(ctx)]

    assert "earlier_nomination_assumed_absent" not in codes


@pytest.mark.parametrize(
    ("ended", "raised"),
    [(14, False), (15, True), (16, True)],
    ids=["left-the-day-before", "left-on-the-day", "left-the-day-after"],
)
def test_a_leaver_is_asked_only_about_a_nomination_reached(
    ended: int, raised: bool
) -> None:
    """Named on 15 March: who left on the 14th never held the level."""
    ctx = _named(date(2026, 3, 15))
    period = EmploymentPeriod(_HIRED, date(2026, 3, ended))
    ctx = replace(ctx, request=replace(ctx.request, employment_period=period))

    assert (_earlier_nomination_notice(ctx) is not None) is raised


def test_the_notice_needs_no_hire_date_without_a_hire_clause() -> None:
    """Rules restarting for every hire ask also when no period is stated."""
    ctx = _with_rules(_named(date(2026, 3, 1)), promotion_restart_hired_after=None)
    ctx = replace(ctx, request=replace(ctx.request, employment_period=None))

    assert _earlier_nomination_notice(ctx) is not None


@pytest.mark.parametrize(
    ("category", "day", "raised"),
    [
        (WorkerCategory.IMPIEGATO, date(2026, 3, 16), False),
        (WorkerCategory.IMPIEGATO, date(2026, 3, 1), True),
        (WorkerCategory.QUADRO, date(2026, 3, 16), True),
    ],
    ids=["own-timing-too-late", "own-timing-in-time", "default-timing"],
)
def test_the_passage_is_read_at_the_cutoff_of_the_category(
    category: WorkerCategory, day: date, raised: bool
) -> None:
    """A category paid from the next month is read on 1 March."""
    timing = StepStart(
        default="same_month", by_category={WorkerCategory.IMPIEGATO: "next_month"}
    )
    ctx = _with_rules(_named(day), step_start=timing)

    issue = _earlier_nomination_notice(replace(ctx, worker_category=category))

    assert (issue is not None) is raised
