"""The notice of a withdrawal at the end of an apprenticeship.

At the end of the training either party may withdraw "ai sensi
dell'articolo 2118 del codice civile, con un preavviso di trenta giorni
decorrente dal medesimo termine" (FIPE art. 60 c. 4; Turismo, accordo
apprendistato 2012 art. 1 c. 4); without a withdrawal the employment goes on
as an ordinary one (D.Lgs. 81/2015 art. 42 c. 4).  The CCNL sets the days
(:attr:`.NoticeRules.apprentice_end_days`); they run from the day after the
last day of training, whatever the act or the band of the level.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.termination.notice.band.models import NoticeBand
from ccnl_engine.termination.notice.types import NoticeStart
from ccnl_engine.termination.notice.workdays import period_of

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.employment.period.inputs import TerminationCause
    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.rules import NoticePeriod
    from ccnl_engine.termination.notice.services import NoticeTerms

__all__ = ["apprentice_end_period"]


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
        The days of the CCNL from the day after the last day of training;
        ``None`` when the CCNL sets none, the training end is not known, or
        the act or the end fall outside it.
    """
    rules, end = terms.rules, terms.training_ended_on
    if rules is None or rules.apprentice_end_days is None or end is None:
        return None
    if event.received_on > end or (ended is not None and ended < end):
        return None
    band = NoticeBand(
        levels=(terms.level,), causes=(cause,), days=rules.apprentice_end_days
    )
    return period_of(
        band, end, NoticeStart.DAY_AFTER, None, terms.holidays, terms.absences
    )
