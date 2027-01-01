"""Which months without work suspend Fondo Est: the kind of leave decides.

Regulation of the fund, art. 3 ("aspettativa non retribuita"), circular 2/2010
(the parental leave and the unpaid leave for sickness are such) and FAQ (the
compulsory maternity leave has the contribution due).  Commercio level 4: 13.00
of the employer and 2.00 of the worker a month; Ortofrutticoli: 10.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import cast

from italian_payroll_engine.events import (
    BonusEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
)
from italian_payroll_engine.period.context.outcome.rules import (
    _leave_days,
    _with_earlier,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_D = Decimal
_JULY = (date(2026, 7, 1), date(2026, 7, 31))


def _parental(first: date = _JULY[0], last: date = _JULY[1]) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first, last, child_born_on=date(2020, 1, 1), taken=ParentalLeaveTaken(0, 0, 0)
    )


def test_a_leave_of_another_month_holds_no_day_of_this_one() -> None:
    """The parental leave of July holds no day of September, a bonus none ever."""
    september = (date(2026, 9, 1), date(2026, 9, 30))
    terms = cast("SicknessTerms", None)
    assert _leave_days(_parental(), september, terms) == frozenset()
    assert _leave_days(BonusEvent(_JULY[0], _D(100)), _JULY, terms) == frozenset()


def test_parental_leave_only_suspends_employed_days_in_its_span() -> None:
    """Fondo Est circular 2/2010 includes parental leave, clipped to employment."""
    event = _parental(date(2026, 6, 24), date(2026, 7, 3))
    employed = (date(2026, 7, 2), date(2026, 7, 31))
    assert _leave_days(event, employed, SicknessTerms()) == frozenset({
        date(2026, 7, 2),
        date(2026, 7, 3),
    })


def test_sickness_history_picks_earlier_episodes_but_not_current_or_later() -> None:
    """Only the earlier three days are available to price this relapse."""
    earlier = SicknessEpisode("first", date(2026, 7, 2), date(2026, 7, 4))
    current = SicknessEpisode(
        "relapse", date(2026, 7, 7), date(2026, 7, 9), relapse_of="first"
    )
    later = SicknessEpisode("later", date(2026, 7, 13), date(2026, 7, 14))
    terms = SicknessTerms(employed=_JULY)
    actual = _with_earlier(terms, current, (later, current, earlier))
    assert actual.history.episodes == (earlier,)
    assert actual.history.offset(current) == 3
    assert terms.history.episodes == ()
