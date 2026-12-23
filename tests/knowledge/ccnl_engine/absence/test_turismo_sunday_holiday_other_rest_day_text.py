"""A holiday on a Sunday for a worker who rests on Monday, Turismo art. 127.

CCNL Turismo 20 February 2010 (scan, page image p. 123).  C. 3: "nessuna
detrazione dovrà essere fatta sulle normali retribuzioni in caso di mancata
prestazione di lavoro nelle suindicate festività".  C. 4: "A tutto il personale
assente nelle giornate di festività, per riposo settimanale, per malattia,
infortunio, dovrà essere corrisposta una giornata di retribuzione contrattuale
senza alcuna maggiorazione".  C. 7 and art. 220: who works the holiday has the
hours with 20% on top of the normal pay.

1 November 2026 is a Sunday; level 4, 1,695.69 a month, 172 hours.  With the
rest on Sunday the day is of c. 4: 1,695.69 / 26 = 65.22.  With the rest on
Monday it is a working day: at home for the holiday, the monthly pay holds it;
at work for 8 hours, 1,695.69 / 172 * 8 = 78.87 and 20% of it, 15.77; sick, c. 4
owes the day and the run says it does not price it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import HolidayWorkEvent, SicknessEpisode
from ccnl_engine.inputs import Weekday
from tests.knowledge.ccnl_engine.turismo_cases import MAIN, SMALL, run

_ALL_SAINTS = date(2026, 11, 1)
_MONTH = Decimal("1695.69")


def test_a_day_off_for_the_holiday_is_in_the_monthly_pay() -> None:
    """C. 3: nothing is added and nothing is taken away."""
    at_rest = run("regular", 11, weekly_rest_day=Weekday.SUNDAY)
    at_home = run("regular", 11, weekly_rest_day=Weekday.MONDAY)

    assert at_rest.period_gross == _MONTH + Decimal("65.22")
    assert at_home.period_gross == _MONTH


def test_the_holiday_worked_has_its_hours_and_the_premium() -> None:
    """C. 7: 78.87 + 15.77 on top of the month."""
    worked = HolidayWorkEvent(_ALL_SAINTS, hours=Decimal(8))
    result = run("regular", 11, events=(worked,), weekly_rest_day=Weekday.MONDAY)

    assert result.period_gross == _MONTH + Decimal("78.87") + Decimal("15.77")


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_the_holiday_of_a_sick_worker_is_reported_as_missing(ccnl: str) -> None:
    """C. 4: the run is not final and names the day."""
    sick = SicknessEpisode("s", date(2026, 10, 26), date(2026, 11, 10))
    result = run(
        "regular", 11, ccnl=ccnl, events=(sick,), weekly_rest_day=Weekday.MONDAY
    )
    (issue,) = (
        i for i in result.issues if i.code == "sunday_holiday_in_absence_unpriced"
    )

    assert issue.blocks
    assert "2026-11-01" in issue.message
    assert "Art. 127" in issue.message
