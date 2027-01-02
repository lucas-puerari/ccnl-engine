"""Notice of a passage to a higher level the worker's months may have reached.

A CCNL may move a worker to the next level after some months at a level, or
close a level from a day (``Level.passages``).  The run does not apply it: the
job, a title of study or a company agreement decide, so the level stays the
caller's fact.
"""

from __future__ import annotations

import calendar
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.cohort.rules import hire_date
from italian_payroll_engine.compensation.entry.service.rules import months_later
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.compensation.entry.models import LevelPassage
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "HIRE_DATE_UNSTATED",
    "LEVEL_CLOSED",
    "LEVEL_PASSAGE_REACHED",
    "hire_date_notice",
    "passage_issues",
]

#: Notice of a passage by months of service that the run cannot read.
HIRE_DATE_UNSTATED = "level_passage_hire_date_unknown"

#: Notice of a passage of level the months known to the run have reached.
LEVEL_PASSAGE_REACHED = "level_passage_reached"
#: Notice of a level the CCNL has closed to the worker.
LEVEL_CLOSED = "level_closed"


def passage_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the notices of the passages the months at the level reach.

    The months run from ``Employment.level_started_on``, else from the hire.
    The month that holds the last day of the wait has the notice too.

    Returns:
        A notice that does not block for each passage of the category of the
        worker, or of each category when it is not known, and of the sub-sector
        of the employer, and for a level the
        CCNL has closed; none for an apprentice, whose level is that of the
        end of the training, nor for the months without a known start.
    """
    request, level = ctx.request, ctx.contract.level
    entered = request.level_started_on
    start = entered or hire_date(request.employment_period, request.seniority)
    if isinstance(request.contract_type, Apprentice):
        return ()
    last = _last_day(ctx)
    notices = []
    for passage in level.passages:
        if not _concerns(ctx, passage):
            continue
        if passage.from_day is not None:
            if passage.from_day <= last:
                notices.append(_closed(ctx, passage, passage.from_day))
        elif start and months_later(start, present(passage.after_months)) <= last:
            notices.append(_notice(ctx, passage, start, stated=entered is not None))
    return tuple(notices)


def hire_date_notice(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the notice of a passage by service without the hire date.

    Farmacie art. 3: the farmacista collaboratore of level 1 is in area Q3
    "dopo 24 mesi di servizio nella qualifica".

    Returns:
        A notice that does not block for a level that pays without the date
        (``Level.transition_hire_optional``); nothing with the date, nor for
        an apprentice, whose level is that of the training.
    """
    request, level = ctx.request, ctx.contract.level
    if (
        not level.transition_hire_optional
        or request.employment_period is not None
        or isinstance(request.contract_type, Apprentice)
    ):
        return ()
    return (
        CalculationIssue(
            code=HIRE_DATE_UNSTATED,
            capability="base_salary",
            message=(
                f"the CCNL moves a worker from level {level.code} to level "
                f"{level.transition_to} after {level.transition_service_months} "
                "months of service, and the hire date is not stated: the run pays "
                f"level {level.code}; state Employment.employment_period, or the "
                "new level when the months are past"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )


def _concerns(ctx: RunContext, passage: LevelPassage) -> bool:
    """Whether the passage may be of the category and the sub-sector of the run.

    Returns:
        False for another known category, or for a passage of some
        sub-sectors when the employer states none of them.
    """
    if ctx.worker_category and passage.category not in {None, ctx.worker_category}:
        return False
    sectors = passage.subsectors
    return not sectors or ctx.request.employer.subsector in sectors


def _last_day(ctx: RunContext) -> date:
    """Return the last day of the month of the run, or of the employment.

    Returns:
        The earlier of the two when the employment ends in the month.
    """
    day, period = ctx.contract.tctx.competence, ctx.request.employment_period
    last = day.replace(day=calendar.monthrange(day.year, day.month)[1])
    ended = None if period is None else period.ended_on
    return last if ended is None else min(last, ended)


def _more(ctx: RunContext, passage: LevelPassage) -> Decimal:
    """Return what the minimo of the higher level has over that of the level.

    Returns:
        The difference of a month at full time.
    """
    day = ctx.contract.tctx.competence
    target = ctx.contract.ccnl.level_by_code(passage.to)
    return target.base_salary.value_at(day) - ctx.contract.level.base_salary.value_at(
        day
    )


def _issue(code: str, message: str, passage: LevelPassage) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability="base_salary",
        message=message,
        status=CalculationStatus.FINAL,
        source=passage.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _closed(ctx: RunContext, passage: LevelPassage, day: date) -> CalculationIssue:
    level = ctx.contract.level.code
    return _issue(
        LEVEL_CLOSED,
        f"the CCNL closes level {level} from {day} to the workers "
        f"{passage.condition}, who belong to level {passage.to}. The minimo of "
        f"{passage.to} is {_more(ctx, passage)} a month higher at full time, and "
        f"the amounts shown keep {level}: state level {passage.to} for such a "
        "worker",
        passage,
    )


def _notice(
    ctx: RunContext, passage: LevelPassage, start: date, *, stated: bool
) -> CalculationIssue:
    level, months = ctx.contract.level.code, present(passage.after_months)
    who = "a worker" if passage.category is None else f"the {passage.category} category"
    condition = passage.condition
    asks = (
        f"; it is of the workers {condition}: the run does not know who meets "
        "this condition, so the notice also reaches who does not"
        if condition
        else ""
    )
    since = "the start at the level" if stated else "the hire"
    return _issue(
        LEVEL_PASSAGE_REACHED,
        f"the CCNL moves {who} from level {level} to level {passage.to} "
        f"after {months} months{asks}. Counted from "
        f"{since}, {start}, they end on {months_later(start, months)}. "
        f"The minimo of {passage.to} is {_more(ctx, passage)} a month higher at "
        f"full time, and the amounts shown keep {level}: state the new level when "
        "the passage is due, or Employment.level_started_on when the worker "
        "entered the level later",
        passage,
    )
