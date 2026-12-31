"""The notice of an apprentice, during the training and at its end.

During the training a CCNL may set a notice of its own
(:attr:`.NoticeRules.apprentice_bands`): Chimica PMI art. 62, one month "per i
lavoratori assunti con contratti di apprendistato, per i quali il rapporto di
lavoro si risolva prima dell'eventuale trasformazione a tempo indeterminato".

At the end of the training either party may withdraw "ai sensi
dell'articolo 2118 del codice civile, con un preavviso di trenta giorni
decorrente dal medesimo termine" (FIPE art. 60 c. 4; Turismo, accordo
apprendistato 2012 art. 1 c. 4); without a withdrawal the employment goes on
as an ordinary one (D.Lgs. 81/2015 art. 42 c. 4).  The CCNL sets the days
(:attr:`.NoticeRules.apprentice_end_days`) or sends to the notice of the
level (:attr:`.NoticeRules.apprentice_end_by_level`); either runs from the day
after the last day of training, whatever the act.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.service.rules import service_band
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import period_of

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.contract.types import Permanent
    from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["apprentice_end_period", "apprentice_notice"]


def apprentice_notice(
    rules: NoticeRules | None, contract: Permanent | Apprentice | FixedTerm
) -> NoticeRules | None:
    """Return the notice of the contract, that of the apprentices for one.

    Returns:
        ``rules`` with its ``apprentice_bands`` in place of its bands for an
        apprentice, and its ``apprentice_probation_notice`` as the notice
        within the probation; ``None`` if apprentices are excluded without
        a substitute; else ``rules``, as for a worker kept on after training.
    """
    if rules is None:
        return rules
    if not isinstance(contract, Apprentice):
        return rules
    if rules.apprentices_excluded:
        return None
    own = rules.apprentice_probation_notice
    if own is not None:
        rules = rules.model_copy(update={"probation_notice": own})
    if not rules.apprentice_bands:
        return rules
    return rules.model_copy(update={"bands": rules.apprentice_bands})


def apprentice_end_period(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    cause: TerminationCause,
    ended: date | None,
) -> NoticePeriod | None:
    """Return the notice of a withdrawal at the end of the training.

    A withdrawal is at the end of the training when its act is received on
    or before the last day of training and the employment ends on or after
    it (or the end is not stated).

    Returns:
        The notice from the day after the last day of training; ``None``
        when the CCNL sets none, the training end is not known, the act or
        the end fall outside it, or the band of the level is not known.
    """
    end = terms.training_ended_on
    if end is None or event.received_on > end or (ended is not None and ended < end):
        return None
    band = _end_band(event, terms, cause)
    if band is None:
        return None
    return period_of(
        band,
        end,
        NoticeStart.DAY_AFTER,
        terms.week_days,
        terms.holidays,
        terms.absences,
    )


def _end_band(
    event: NoticeIndemnityEvent, terms: NoticeTerms, cause: TerminationCause
) -> NoticeBand | None:
    """Return the band of a withdrawal at the end of the training.

    Returns:
        The days of the CCNL, or the band of the level for the service on
        the day of the act when the CCNL sends to it; ``None`` when it sets
        neither or the service is not stated.
    """
    rules = terms.rules
    if rules is None:
        return None
    if rules.apprentice_end_months is not None and cause is TerminationCause.DISMISSAL:
        return NoticeBand(
            levels=(terms.level,), causes=(cause,), months=rules.apprentice_end_months
        )
    if rules.apprentice_end_days is not None:
        return NoticeBand(
            levels=(terms.level,), causes=(cause,), days=rules.apprentice_end_days
        )
    if not rules.apprentice_end_by_level or terms.seniority is None:
        return None
    return service_band(terms, cause, event.received_on, terms.ground)[0]
