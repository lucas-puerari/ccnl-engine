"""The patron saint holiday option: its missing choice.

An employer that replaces the patron saint holiday with permits (Logistica
Confetra art. 60 c. 7) is owed hours the leave accrual credits on the
patron day (:mod:`ccnl_engine.leave.accrual.patron`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.coincidence import patron_day
from ccnl_engine.compensation.sunday_holiday.rules import clause_of, employed, rest_day
from ccnl_engine.compensation.sunday_holiday.services import CAPABILITY
from ccnl_engine.employer.option.models import PATRON_PERMITS
from ccnl_engine.employer.option.rules import option_issue, option_unknown

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.period.context.services import RunContext

__all__ = ["patron_option_issue"]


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
