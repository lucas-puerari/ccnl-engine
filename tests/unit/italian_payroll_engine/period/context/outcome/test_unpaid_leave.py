"""Which months without work suspend Fondo Est: the kind of leave decides.

Regulation of the fund, art. 3 ("aspettativa non retribuita"), circular 2/2010
(the parental leave and the unpaid leave for sickness are such) and FAQ (the
compulsory maternity leave has the contribution due).  Commercio level 4: 13.00
of the employer and 2.00 of the worker a month; Ortofrutticoli: 10.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.events import (
    BonusEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.period.context.outcome.rules import _leave_days

if TYPE_CHECKING:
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
