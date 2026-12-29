"""Turismo and FIPE: a short sickness that starts on a holiday.

CCNL Turismo of 20 February 2010, page images.  Art. 228 c. 5 (p. 184) leaves the
first waiting day to the worker unless the sickness lasts more than three days.
Art. 127 c. 4 (p. 123): "A tutto il personale assente nelle giornate di
festività, per riposo settimanale, per malattia, infortunio, dovrà essere
corrisposta una giornata di retribuzione contrattuale".  The pay of the holiday
is not the pay of the waiting day: it is due on the first day too.  FIPE has the
same two clauses.

Tuesday 8 December 2026, level 4: Turismo 1,695.69 / 26 = 65.22, small hotels
1,688.98 / 26 = 64.96, FIPE 1,692.69 / 26 = 65.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

_FIPE = "pubblici-esercizi-fipe-angem"
_CATERING = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"


def _waiting(ccnl: str, first: int, last: int) -> Decimal:
    episode = SicknessEpisode("s", date(2026, 12, first), date(2026, 12, last))
    result = run("regular", 12, ccnl=ccnl, events=(episode,))
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_crnz")), Decimal(0)
    )


@pytest.mark.parametrize(
    ("ccnl", "day"),
    [(MAIN, "65.22"), (SMALL, "64.96"), (_FIPE, "65.10"), (_CATERING, "65.10")],
)
def test_the_holiday_is_paid_on_the_first_day_too(ccnl: str, day: str) -> None:
    """Sick on the holiday alone: a whole day, nothing before."""
    assert _waiting(ccnl, 8, 8) == Decimal(day)


def test_an_ordinary_first_day_stays_with_the_worker() -> None:
    """Monday 7 alone pays nothing; 7 and 8 pay the second day only."""
    assert _waiting(MAIN, 7, 7) == Decimal(0)
    assert _waiting(MAIN, 7, 8) == Decimal("65.22")
