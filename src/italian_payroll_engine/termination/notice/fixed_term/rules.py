"""The share of the pay left to the term a fixed-term contract ended early owes.

Turismo art. 211 c. 1 and Pubblici esercizi art. 97 c. 1 owe the whole pay
from the day after the last day of the employment to the agreed term on a
dismissal without just cause: the dismissal of a fixed-term contract before
its term needs a just cause (art. 2119 c.c.), so any other is unjustified.
Pubblici esercizi art. 96 c. 1 owes half of it when the employer of a
seasonal business closes early or reduces the staff for just cause, arts. 241
and 255 c. 1 when any stabilimento balneare or albergo diurno does; the
other dismissals for just cause (the worker's fault) and every other end
owe nothing.

The pay left is the months and days from the day after the end to the term,
a day a thirtieth of a month, as the indemnity of a notice not given counts
a band of months and days
(:func:`~italian_payroll_engine.termination.notice.workdays.rules.
band_months`).  Art. 96 reads "la metà della retribuzione che essi avrebbero
dovuto percepire per effetto del contratto a termine": the pay the closure
takes away, the one left to the term, as art. 97 counts it.  Half of the
pay of the whole contract would pay more for a closure for just cause on
the last week than art. 97 pays for an unjustified one.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.causes.types import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.rules import add_months

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
    from italian_payroll_engine.termination.notice.fixed_term.models import FixedTermEnd
    from italian_payroll_engine.termination.notice.models import NoticeRules

__all__ = [
    "CLOSURE_GROUNDS",
    "closure_covered",
    "held_to_term",
    "months_left",
    "owed_share",
]

_DAY = timedelta(days=1)
_MONTH_DAYS = Decimal(30)
_WHOLE = Decimal(1)
#: The grounds of a dismissal for just cause that art. 96 pays half for: the
#: early closure of the business and the reduction of its staff.
CLOSURE_GROUNDS = frozenset({DismissalGround.CLOSURE, DismissalGround.JUSTIFIED_REASON})


def held_to_term(rules: NoticeRules | None, contract: FixedTerm | None) -> bool:
    """Return whether the notice of a resignation ends by the agreed term.

    Returns:
        ``True`` for a fixed-term ``contract`` under a CCNL that says so
        (:attr:`.FixedTermResignation.within_term`).
    """
    clause = None if rules is None else rules.fixed_term_resignation
    return contract is not None and clause is not None and clause.within_term


def months_left(ended_on: date, term_ends_on: date) -> Decimal:
    """Return the monthly pays from the day after ``ended_on`` to the term.

    Returns:
        The whole calendar months from the day after ``ended_on`` that end
        by ``term_ends_on``, and the days left after them, a day a thirtieth;
        zero when the employment ends on or after the term.
    """
    first = ended_on + _DAY
    if first > term_ends_on:
        return Decimal(0)
    months = 0
    while add_months(first, months + 1) - _DAY <= term_ends_on:
        months += 1
    days = (term_ends_on - add_months(first, months)).days + 1
    return Decimal(months) + Decimal(days) / _MONTH_DAYS


def closure_covered(
    rules: NoticeRules | None, subsector: str | None, *, seasonal: bool
) -> bool:
    """Return whether the closure share covers the business of the employer.

    Returns:
        ``True`` for a seasonal business and for a sub-sector the CCNL owes
        the share to whatever the business.
    """
    rule = None if rules is None else rules.fixed_term_end
    return seasonal or (rule is not None and subsector in rule.closure_subsectors)


def owed_share(
    rule: FixedTermEnd,
    cause: TerminationCause,
    just_cause: bool | None,
    ground: DismissalGround | None,
    *,
    covered: bool,
) -> Decimal | None:
    """Return the share of the pay left the end of the contract owes.

    Returns:
        The whole pay on a dismissal without just cause; the closure share
        of ``rule`` on a dismissal for just cause on a closure ground by a
        business the clause covers (``covered``); ``None`` when nothing is
        owed.
    """
    if cause is not TerminationCause.DISMISSAL:
        return None
    if just_cause is False:
        return _WHOLE
    if (
        rule.closure_share is not None
        and just_cause
        and covered
        and ground in CLOSURE_GROUNDS
    ):
        return rule.closure_share
    return None
