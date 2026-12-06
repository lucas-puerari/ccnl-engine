"""The patron saint holiday option: its missing choice and its permits path.

An employer that replaces the patron saint holiday with permits (Logistica
Confetra art. 60 c. 7) is owed hours the engine does not accrue: the run of
the month of the patron day traverses the limitation the CCNL declares for
them (:func:`patron_permit_paths`).
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.coincidence import patron_day
from ccnl_engine.compensation.sunday_holiday.rules import clause_of, employed, rest_day
from ccnl_engine.compensation.sunday_holiday.services import CAPABILITY
from ccnl_engine.employer.option.models import PATRON_PERMITS, PATRON_REPLACED
from ccnl_engine.employer.option.rules import (
    option_choice,
    option_issue,
    option_unknown,
)

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.period.context.services import RunContext

__all__ = ["PERMIT_ACCRUAL_VARIANT", "patron_option_issue", "patron_permit_paths"]

#: Variant of the CCNL limitation of the permits that replace the patron.
PERMIT_ACCRUAL_VARIANT = "patron_permit_accrual"


def patron_permit_paths(ctx: RunContext) -> frozenset[str]:
    """Return the limitation path of permits owed in place of the patron.

    The permits accrue on the day of the holiday (art. 60 c. 7): the run of
    its month, within the employment, of an employer that chose them
    traverses ``<ccnl id>/patron_permit_accrual`` (a limitation only the
    CCNLs that declare it report).  An unstated patron day dates nothing.

    Returns:
        The path, or nothing.
    """
    employer = ctx.request.employer
    declared = ctx.contract.ccnl.parameters.employer_options
    patron = employer.patron_saint_day
    period = ctx.request.period_id
    if (
        option_choice(declared, employer.options, PATRON_PERMITS) != PATRON_REPLACED
        or patron is None
        or int(patron[:2]) != period.month
    ):
        return frozenset()
    try:
        day = date(period.year, period.month, int(patron[3:]))
    except ValueError:  # 29 February in a common year
        return frozenset()
    if not employed(ctx, day):
        return frozenset()
    return frozenset({f"{ctx.contract.ccnl.meta.ccnl_id}/{PERMIT_ACCRUAL_VARIANT}"})


def patron_option_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of a patron holiday whose fate is open.

    Returns:
        An incomplete issue naming the option when the CCNL lets the
        employer replace the patron saint holiday with permits, fixes no
        default, the employer states no choice and the clause would pay the
        coincidence of the patron day in the month of the run; else
        ``None``.
    """
    employer = ctx.request.employer
    declared = ctx.contract.ccnl.parameters.employer_options
    if not option_unknown(declared, employer.options, PATRON_PERMITS):
        return None
    clause = clause_of(ctx)
    period = ctx.request.period_id
    calendar = ctx.repo.load_national_holidays().holidays
    dated = [(holiday, holiday.on(period.year)) for holiday in calendar]
    day = patron_day(
        clause, employer.patron_saint_day, period.year, dated, rest_day(ctx, clause)
    )
    if day is None or day.month != period.month or not employed(ctx, day):
        return None
    return option_issue(
        PATRON_PERMITS,
        CAPABILITY,
        "the coincidence quota of the patron saint holiday is left out",
    )
