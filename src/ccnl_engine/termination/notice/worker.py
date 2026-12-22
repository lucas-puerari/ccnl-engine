"""The notice of a termination the employer does not owe an indemnity for.

Two cases leave the employer nothing to pay.  An act received within the
probation the employment states (``EmploymentPeriod.probation_until``) ends
it without notice (art. 2096 c.c.).  A resignation without just cause owes
the notice to the employer: worked in full it settles nothing, so only the
unworked days of the notice of the CCNL band make the worker owe the
indemnity (art. 2118 c.c.): :mod:`~ccnl_engine.termination.notice.debt`.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.termination.notice.apprentice.rules import apprentice_end_period
from ccnl_engine.termination.notice.fixed_term.rules import held_to_term
from ccnl_engine.termination.notice.service.rules import service_band
from ccnl_engine.termination.notice.workdays import period_of
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.rules import NoticePeriod
    from ccnl_engine.termination.notice.services import NoticeTerms

__all__ = ["in_probation", "resignation_period", "resignation_unworked_days"]


def in_probation(event: NoticeIndemnityEvent, terms: NoticeTerms) -> bool:
    """Whether the act was received within the stated probation.

    Returns:
        ``True`` when ``probation_until`` is stated and the act falls on or
        before it.
    """
    until = terms.probation_until
    return until is not None and event.received_on <= until


def resignation_period(
    event: NoticeIndemnityEvent, terms: NoticeTerms
) -> NoticePeriod | None:
    """Return the notice period of the CCNL band for a resignation.

    The caller has checked that the bands do not depend on an unstated role.

    Returns:
        The period, owed up to the term of a fixed-term contract when the
        CCNL says so; ``None`` when the CCNL or the seniority does not give
        the band.
    """
    special = apprentice_end_period(
        event, terms, TerminationCause.RESIGNATION, terms.ended_on
    )
    if special is not None:
        return special
    rules, seniority = terms.rules, terms.seniority
    if rules is None or seniority is None:
        return None
    band, _ = service_band(terms, TerminationCause.RESIGNATION, event.received_on)
    if band is None:
        return None
    starts = rules.start_of(band, event.received_on)
    period = period_of(
        band, event.received_on, starts, terms.week_days, terms.holidays, terms.absences
    )
    if held_to_term(rules, terms.fixed_term):
        return replace(period, ends_by=present(terms.fixed_term).term_ends_on)
    return period


def resignation_unworked_days(
    event: NoticeIndemnityEvent, terms: NoticeTerms, ended: date
) -> int | None:
    """Return the days of the resignation notice the worker did not work.

    Returns:
        The unworked days of :func:`resignation_period`, ``None`` without it.
    """
    period = resignation_period(event, terms)
    return None if period is None else period.unworked_days(ended)
