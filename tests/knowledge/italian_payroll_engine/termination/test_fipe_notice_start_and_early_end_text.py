"""FIPE arts. 209 c. 4 and 210 c. 3, 2018 scan pp. 144-145.

"Nei casi di licenziamento il preavviso non può avere inizio né durante la
malattia né durante le ferie"; "Quando il datore di lavoro voglia di sua
iniziativa far cessare il rapporto prima della scadenza del termine di
preavviso, potrà farlo corrispondendo però al dimissionario l'indennità
relativa al periodo di anticipata risoluzione del rapporto."

Level 4 hired on 1 January 2025: 20 days of notice, the month 1,652.69 with
the ratei of the two extra months x 14 / 12 = 1,928.1383, a day a thirtieth.

- Dismissed on 5 March 2026 in a sickness of 2-15 March: the notice runs from
  the 16th to 4 April; out on the 25th, ten days are left: 642.71.  In ferie of
  2-14 March nine days are left: 578.44.
- A resignation received on 10 March has a notice to the 30th.  The employer
  ends it on the 26th: four days, 257.09.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent, SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.fipe_cases import (
    CATERING,
    MAIN,
    amount,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_SICKNESS = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 15))
_FERIE = LeaveTakenEvent(date(2026, 3, 2), LeaveBucket.FERIE, Decimal(12))


@pytest.mark.parametrize("ccnl", [MAIN, CATERING])
@pytest.mark.parametrize(
    ("absence", "due"),
    [(_SICKNESS, "642.71"), (_FERIE, "578.44")],
    ids=["sickness", "ferie"],
)
def test_a_dismissal_notice_waits_for_the_end_of_the_absence(
    ccnl: str, absence: WorkEvent, due: str
) -> None:
    """The days of notice after 25 March are paid."""
    result = run(
        3,
        ccnl=ccnl,
        ended=date(2026, 3, 25),
        events=(NoticeIndemnityEvent(date(2026, 3, 5)), absence),
    )

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize("ccnl", [MAIN, CATERING])
def test_the_employer_pays_the_days_it_took_off_a_resignation(ccnl: str) -> None:
    """Four days from 27 to 30 March, and no debt of the worker."""
    leaving = EmploymentPeriod(
        date(2025, 1, 1),
        date(2026, 3, 26),
        TerminationCause.RESIGNATION,
        just_cause=False,
    )
    ended = NoticeIndemnityEvent(
        date(2026, 3, 10), withheld_from_worker=False, ended_by_employer=True
    )
    result = run(3, ccnl=ccnl, period=leaving, events=(ended,))

    (decision,) = (
        d for d in result.decisions if d.reason_code == "notice_indemnity_due"
    )
    assert decision.amount == Decimal("257.09")
