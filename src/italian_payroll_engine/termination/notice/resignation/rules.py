"""The notice of a resignation, which the worker owes.

A resignation without just cause owes the notice to the
employer: worked in full it settles nothing, so only the
unworked days of the notice of the CCNL band make the worker owe the
indemnity (art. 2118 c.c.): :mod:`~italian_payroll_engine.termination.notice.debt`.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.apprentice.rules import (
    apprentice_end_period,
)
from italian_payroll_engine.termination.notice.fixed_term.ratio.rules import (
    contract_band,
)
from italian_payroll_engine.termination.notice.fixed_term.rules import held_to_term
from italian_payroll_engine.termination.notice.protection.rules import probation_period
from italian_payroll_engine.termination.notice.service.rules import service_band
from italian_payroll_engine.termination.notice.workdays.rules import period_of
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["resignation_period", "resignation_unworked_days"]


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
    special = probation_period(
        event, terms, TerminationCause.RESIGNATION
    ) or apprentice_end_period(
        event, terms, TerminationCause.RESIGNATION, terms.ended_on
    )
    if special is not None:
        return special
    rules, seniority = terms.rules, terms.seniority
    if rules is None or seniority is None:
        return None
    band, _ = service_band(terms, TerminationCause.RESIGNATION, event.received_on)
    ratio = rules.fixed_term_contract_notice
    if band is not None and ratio is not None and terms.fixed_term is not None:
        if terms.hired_on is not None and terms.fixed_term.term_ends_on is not None:
            band = contract_band(
                band,
                ratio,
                terms.hired_on,
                terms.fixed_term.term_ends_on,
                TerminationCause.RESIGNATION,
            )
        else:
            band = None
    if band is None:
        return None
    starts = rules.start_of(band, event.received_on)
    period = period_of(
        band,
        event.received_on,
        starts,
        terms.week_days,
        terms.holidays,
        terms.absences,
        work_pattern=terms.work_pattern,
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
