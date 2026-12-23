"""When the yearly amounts of a fund are charged, and to whom."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.period.causes import TerminationCause

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

__all__ = ["PARTIAL_YEAR_VARIANT", "partial_year_paths", "yearly_share"]

#: Day of January after which an enrolment owes twelfths (FIA reg. art. 6).
_ENROLMENT_DAY = 10
#: Variant of the CCNL limitation on a yearly fund in a year served in part.
PARTIAL_YEAR_VARIANT = "health_fund_partial_year"


def partial_year_paths(ctx: RunContext) -> frozenset[str]:
    """Return the limitation path of a yearly fund in a year served in part.

    A fund charged whole in named months (``charged_in_month`` or
    ``charged_in_months``) is exact for a year served whole; the run of a
    worker hired after 1 January or leaving within the year of the run
    traverses ``<ccnl id>/health_fund_partial_year`` (a limitation only
    the CCNLs that declare it report).  A fund with ``enrolment_twelfths``
    settles the hiring and the dismissal: only another end in the year
    traverses it.

    Returns:
        The path, or nothing.
    """
    period = ctx.request.employment_period
    funds = ctx.contract.ccnl.parameters.health_funds
    if period is None or not any(f.charged_yearly for f in funds):
        return frozenset()
    year = ctx.contract.tctx.competence.year
    ended = period.ended_on
    leaves = ended is not None and ended.year == year
    if all(f.enrolment_twelfths for f in funds if f.charged_yearly):
        open_end = leaves and period.ended_by is not TerminationCause.DISMISSAL
    else:
        open_end = leaves or period.started_on > date(year, 1, 1)
    if not open_end:
        return frozenset()
    return frozenset({f"{ctx.contract.ccnl.meta.ccnl_id}/{PARTIAL_YEAR_VARIANT}"})


def yearly_share(fund: ContractualFund, ctx: RunContext) -> Decimal | None:
    """Return the share of the yearly amounts the run is charged.

    Returns:
        ``None`` for a fund charged a twelfth every month; otherwise the
        share of the month (zero in a month not charged), after the hiring
        and the dismissal of a fund with ``enrolment_twelfths``; zero for a
        worker hired in the year of a fund owed for the staff of the year
        before.
    """
    day = ctx.contract.tctx.competence
    charged = fund.charged_on(day)
    if charged is None:
        return None
    parts = fund.yearly_parts
    share = Decimal(1) / parts if charged else Decimal(0)
    period = ctx.request.employment_period
    if period is None:
        return share
    start, end = period.started_on, period.ended_on
    if not fund.enrolment_twelfths:
        left_out = fund.prior_year_staff and start.year == day.year
        return Decimal(0) if left_out else share
    if start.year == day.year and start > date(day.year, 1, _ENROLMENT_DAY):
        months_left = Decimal(12 - start.month)
        return months_left / 12 if day.month == start.month else Decimal(0)
    dismissed = period.ended_by is TerminationCause.DISMISSAL
    if end is not None and dismissed and (end.year, end.month) == (day.year, day.month):
        later = sum(1 for month in fund.charged_in_months if month > day.month)
        return share + Decimal(later) / parts
    return share
