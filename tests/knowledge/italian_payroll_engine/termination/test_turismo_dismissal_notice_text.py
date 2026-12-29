"""Turismo art. 188 c. 4, art. 190 and art. 107, 2010 scan pp. 112 and 159.

"Nei casi di licenziamento il preavviso non può avere inizio né durante la
malattia né durante le ferie."  Level 4, hired 1 January 2025: 20 days of
notice (art. 187, p. 158), the month 1,660.69 (small hotels 1,653.98) with
the ratei of the two extra months, 14/12, a day a thirtieth.

- Dismissed on 5 March 2026 in a sickness, or a work injury, of 2-15 March:
  the notice starts on the 16th and ends on 4 April; the last day worked is
  the 25th, ten days are left.  1,660.69 x 14/12 x 10/30 = 645.82;
  1,653.98 x 14/12 x 10/30 = 643.21.  Counted from the 6th, nothing.
- In ferie of 2-14 March: from the 15th to 3 April, nine days are left.
  1,660.69 x 14/12 x 9/30 = 581.24; 1,653.98 x 14/12 x 9/30 = 578.89.
- Art. 190 c. 1: a resignation for just cause has the indemnity of the
  whole notice.  1,660.69 x 14/12 x 20/30 = 1,291.65; 1,286.43.
- Art. 107 c. 1: "Durante il periodo di prova o alla fine di esso è reciproco
  il diritto alla risoluzione del rapporto di lavoro, senza obbligo di
  preavviso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_RECEIVED = date(2026, 3, 5)
_SICKNESS = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 15))
_INJURY = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 15))
_FERIE = LeaveTakenEvent(date(2026, 3, 2), LeaveBucket.FERIE, Decimal(12))


@pytest.mark.parametrize(
    ("ccnl", "absence", "due"),
    [
        (MAIN, _SICKNESS, Decimal("645.82")),
        (MAIN, _INJURY, Decimal("645.82")),
        (MAIN, _FERIE, Decimal("581.24")),
        (SMALL, _SICKNESS, Decimal("643.21")),
        (SMALL, _INJURY, Decimal("643.21")),
        (SMALL, _FERIE, Decimal("578.89")),
    ],
    ids=[
        f"{ccnl}-{absence}"
        for ccnl in (MAIN, SMALL)
        for absence in ("sickness", "injury", "ferie")
    ],
)
def test_a_dismissal_notice_waits_for_the_end_of_the_absence(
    ccnl: str, absence: WorkEvent, due: Decimal
) -> None:
    """The days of notice after 25 March are paid."""
    result = run(
        "regular",
        3,
        ccnl=ccnl,
        ended=date(2026, 3, 25),
        events=(NoticeIndemnityEvent(_RECEIVED), absence),
    )

    assert amount(result, "_evt0") == due


@pytest.mark.parametrize(
    ("ccnl", "due"),
    [(MAIN, Decimal("1291.65")), (SMALL, Decimal("1286.43"))],
    ids=[MAIN, SMALL],
)
def test_a_resignation_for_just_cause_has_the_notice_paid(
    ccnl: str, due: Decimal
) -> None:
    """Twenty days for the worker who leaves on 5 March for just cause."""
    leaving = EmploymentPeriod(
        date(2025, 1, 1), _RECEIVED, TerminationCause.RESIGNATION, just_cause=True
    )
    result = run(
        "regular",
        3,
        ccnl=ccnl,
        period=leaving,
        events=(NoticeIndemnityEvent(_RECEIVED),),
    )

    assert amount(result, "_evt0") == due


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_no_notice_is_owed_in_the_probation(ccnl: str) -> None:
    """Dismissed on 10 March, in a probation to the 30th: nothing."""
    hired, ended = date(2026, 3, 1), date(2026, 3, 10)
    in_probation = EmploymentPeriod(
        hired,
        ended,
        TerminationCause.DISMISSAL,
        just_cause=False,
        probation_until=date(2026, 3, 30),
    )
    result = run(
        "regular",
        3,
        ccnl=ccnl,
        hired=hired,
        period=in_probation,
        events=(NoticeIndemnityEvent(ended),),
    )

    assert not [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert "notice_not_owed_in_probation" in {d.reason_code for d in result.decisions}
