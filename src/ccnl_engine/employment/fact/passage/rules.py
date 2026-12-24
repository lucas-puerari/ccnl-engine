"""Notice of a passage to a higher level the worker's months may have reached.

A CCNL may move a worker to the next level after some months at a level
(``Level.passages``).  The run does not apply it: the job, a title of study
or a company agreement decide, so the level stays the caller's fact.
"""

from __future__ import annotations

import calendar
from typing import TYPE_CHECKING

from ccnl_engine.compensation.cohort.rules import hire_date
from ccnl_engine.compensation.entry.service import months_later
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause
from ccnl_engine.employment.inputs import Apprentice

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.entry.models import LevelPassage
    from ccnl_engine.period.context.services import RunContext

__all__ = ["LEVEL_PASSAGE_REACHED", "passage_issues"]

#: Notice of a passage of level the months known to the run have reached.
LEVEL_PASSAGE_REACHED = "level_passage_reached"


def passage_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the notices of the passages the months at the level reach.

    The months run from ``Employment.level_started_on``, else from the hire.
    The month that holds the last day of the wait has the notice too.

    Returns:
        A notice that does not block for each passage of the category of the
        worker, or of each category when it is not known; none for an
        apprentice, whose level is that of the end of the training, or
        without a known start.
    """
    request, level = ctx.request, ctx.contract.level
    entered = request.level_started_on
    start = entered or hire_date(request.employment_period, request.seniority)
    if start is None or isinstance(request.contract_type, Apprentice):
        return ()
    last = _last_day(ctx)
    return tuple(
        _notice(ctx, passage, start, stated=entered is not None)
        for passage in level.passages
        if ctx.worker_category is None
        or passage.category in {None, ctx.worker_category}
        if months_later(start, passage.after_months) <= last
    )


def _last_day(ctx: RunContext) -> date:
    """Return the last day of the month of the run, or of the employment.

    Returns:
        The earlier of the two when the employment ends in the month.
    """
    day, period = ctx.contract.tctx.competence, ctx.request.employment_period
    last = day.replace(day=calendar.monthrange(day.year, day.month)[1])
    ended = None if period is None else period.ended_on
    return last if ended is None else min(last, ended)


def _notice(
    ctx: RunContext, passage: LevelPassage, start: date, *, stated: bool
) -> CalculationIssue:
    level, day = ctx.contract.level, ctx.contract.tctx.competence
    target = ctx.contract.ccnl.level_by_code(passage.to)
    more = target.base_salary.value_at(day) - level.base_salary.value_at(day)
    who = "a worker" if passage.category is None else f"the {passage.category} category"
    condition = passage.condition
    asks = (
        f"; it is of the workers {condition}: the run does not know who meets "
        "this condition, so the notice also reaches who does not"
        if condition
        else ""
    )
    since = "the start at the level" if stated else "the hire"
    return CalculationIssue(
        code=LEVEL_PASSAGE_REACHED,
        capability="base_salary",
        message=(
            f"the CCNL moves {who} from level {level.code} to level {passage.to} "
            f"after {passage.after_months} months{asks}. Counted from "
            f"{since}, {start}, they end on "
            f"{months_later(start, passage.after_months)}. The minimo of "
            f"{passage.to} is {more} a month higher at full time, and the "
            f"amounts shown keep {level.code}: state the new level when the "
            "passage is due, or Employment.level_started_on when the worker "
            "entered the level later"
        ),
        status=CalculationStatus.FINAL,
        source=passage.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
