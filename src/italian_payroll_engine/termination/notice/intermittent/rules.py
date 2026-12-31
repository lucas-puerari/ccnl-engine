"""The indemnity in place of the notice of an intermittent worker.

The bands of the CCNL are months of a worker paid by the month: an
intermittent worker has a notice in hours, a share of those he worked in the
last year, each paid at the hour of the monthly pay with its ratei of the
extra months (art. 2121 c.c.).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.termination.notice.band.services import _issue
from italian_payroll_engine.termination.notice.inputs import employer_owes
from italian_payroll_engine.termination.notice.posting.services import decided, post
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.posting.services import Inputs
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["intermittent_notice"]


def intermittent_notice(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    stated: tuple[TerminationCause, bool | None],
    inputs: Inputs,
    ctx: _EventHandlerCtx,
) -> EventEffect | None:
    """Return the effect of the end of an intermittent worker's employment.

    Returns:
        ``None`` for any other worker, or without the clause; the indemnity
        of a dismissal, or the ``missing_fact`` issue of the hours of the last
        year; the ``incomplete`` issue of an end the clause does not measure,
        where a notice is owed; else a nil decision.
    """
    clause = None if terms.rules is None else terms.rules.intermittent
    if clause is None or clause.role not in (terms.roles or ()):
        return None
    cause, just_cause = stated
    if not employer_owes(cause, just_cause) and (
        cause is not TerminationCause.RESIGNATION
    ):
        nil = decided(terms, "notice_not_owed", Decimal(0), inputs)
        return EventEffect(decisions=[nil])
    if cause is not TerminationCause.DISMISSAL:
        return _issue(
            "notice_intermittent_not_measured",
            f"the CCNL ({terms.rule}) measures the notice of an intermittent "
            f"worker on a dismissal only: that of a {cause.value} is not computed",
        )
    if event.hours_worked_last_year is None:
        return _issue(
            "notice_intermittent_hours_unknown",
            "the notice of an intermittent worker is a share of the hours of the "
            "last year (NoticeIndemnityEvent.hours_worked_last_year), which are "
            "not stated",
            fact="hours_worked_last_year",
        )
    hours = event.hours_worked_last_year * clause.worked_share
    hourly = terms.monthly_with_ratei / present(terms.month_hours)
    inputs |= {
        "hours_worked_last_year": event.hours_worked_last_year,
        "notice_hours": hours,
        "hourly_pay": hourly,
    }
    tfr = present(terms.rules).tfr_base is True
    return post(money(hours * hourly), terms, inputs, ctx, (), tfr=tfr)
