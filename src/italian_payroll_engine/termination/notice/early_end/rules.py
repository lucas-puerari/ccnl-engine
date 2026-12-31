"""The days an employer owes when it ends the notice of a resignation early.

A worker who resigns works the notice; the employer that ends the employment
before it is over, "di sua iniziativa", pays the days left where the CCNL says
so (Commercio art. 256: "dovrà corrispondere al lavoratore l'indennità
sostitutiva [...] per il periodo di anticipata risoluzione del rapporto di
lavoro"; Turismo art. 189 c. 2).  When the worker asks to leave at once the
employer may waive the notice, and nobody owes anything: that is a
resignation whose indemnity is not withheld.

The caller states which it was (``NoticeIndemnityEvent.ended_by_employer``).
The worker then owes nothing.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.band.services import (
    _employer_period,
    _issue,
    _unstated,
)
from italian_payroll_engine.termination.notice.inputs import employer_owes
from italian_payroll_engine.termination.notice.posting.services import decided
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_period,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.posting.services import Inputs
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["early_end_period", "ended_by_employer", "owed_period"]


def ended_by_employer(event: NoticeIndemnityEvent, cause: TerminationCause) -> bool:
    """Return whether the employer ended the notice of a resignation early.

    Returns:
        What the event states, on a resignation.

    Raises:
        InvalidInputError: When the event states it on another cause, which
            opens no notice of the worker.
    """
    if event.ended_by_employer is not True:
        return False
    if cause is not TerminationCause.RESIGNATION:
        msg = (
            "NoticeIndemnityEvent.ended_by_employer names the notice of a "
            f"resignation, not of a {cause.value}"
        )
        raise InvalidInputError(
            msg,
            field="NoticeIndemnityEvent.ended_by_employer",
            feature="termination_notice",
        )
    return True


def early_end_period(
    event: NoticeIndemnityEvent, terms: NoticeTerms
) -> tuple[NoticePeriod, str] | EventEffect:
    """Return the notice of the resignation, whose days left the employer owes.

    Returns:
        The notice and the word that stands for the service in the decision;
        the nil decision of a CCNL that frees the employer; or the issue of a
        fact, a band or a clause the CCNL file lacks.
    """
    missing = _unstated(terms, TerminationCause.RESIGNATION)
    if missing is not None:
        return missing
    owed = _owed(terms)
    if owed is False:
        inputs: Inputs = {
            "cause": TerminationCause.RESIGNATION.value,
            "received_on": event.received_on.isoformat(),
            "ended_by_employer": "true",
        }
        return EventEffect(
            decisions=[decided(terms, "notice_not_owed", Decimal(0), inputs)]
        )
    if owed is None:
        return _issue(
            "notice_early_end_rule_missing",
            f"the CCNL file ({terms.rule}) does not say what an employer owes "
            "that ends the notice of a resignation early: the indemnity is not "
            "computed",
        )
    period = resignation_period(event, terms)
    if period is None:
        return _issue(
            "notice_band_missing",
            f"the CCNL notice has no resignation band for level {terms.level}: "
            "the indemnity is not computed",
        )
    return period, "resignation"


def _owed(terms: NoticeTerms) -> bool | None:
    """Return what the clause on the early end says for the category.

    Returns:
        ``None`` when the CCNL says nothing, or says it of other categories.
    """
    rules = present(terms.rules)
    categories = rules.early_end_categories
    if categories and terms.category not in categories:
        return None
    return rules.early_end_indemnity


def owed_period(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    stated: tuple[TerminationCause, bool | None],
    ended: date,
) -> tuple[NoticePeriod, int | str] | EventEffect | None:
    """Return the notice the employer owes, on the stated cause and just cause.

    Returns:
        The notice and the service it is read on, the issue that leaves the
        indemnity out, or ``None`` when the employer owes no notice.
    """
    cause, just_cause = stated
    if ended_by_employer(event, cause) and just_cause is False:
        return early_end_period(event, terms)
    if not employer_owes(cause, just_cause):
        return None
    return _employer_period(event, terms, cause, ended)
