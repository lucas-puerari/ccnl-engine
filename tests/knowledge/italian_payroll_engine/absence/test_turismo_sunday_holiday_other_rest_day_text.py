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
at work for 8 hours, 1,695.69 / 172 * 8 = 78.87 and 20% of it, 15.77; sick or
hurt, c. 4 owes the day.

An operaio, a day 65.2188, small hotels 1,688.98 / 26 = 64.9608.  INPS pays the
same days whatever the rest is: the circular 134368/1981, point 7.2.1, leaves
out "le domeniche" (reproduction of proia.it).  Its daily base is 65.2188 +
1,695.69 x 2 / 300 = 76.5234 (76.2207), the half 38.2617 (38.1104).

- Sick from Monday 26 October to Tuesday 10 November, rest on Monday.  Days
  counted: Sunday 1, 3 to 8, 10, eight in all, 521.75 (519.69).  INPS eight
  weekdays, 306.09 (304.88).  Employer: the whole of the 1st, 65.22; of the 4th
  (art. 128 c. 5) 65.22 - 38.26 = 26.96; from the 5th 75% of five days, 244.57,
  less INPS 191.31 / 0.902433 = 211.99, 32.58; together 124.76 (124.27).
- Sick from Monday 9 to Sunday 15 November: with the rest on Monday the waiting
  days hold two days of pay, 130.44, and four are left, Sunday among them; with
  the rest on Sunday 195.66 and three.  Six days in both, and INPS 114.79.
- Hurt on 26 October: from the fourth day INAIL pays 46.0071 a day
  (1,695.69 / 172 x 40 / 6 x 60% x 14 / 12 for the 13th and 14th).
  Ten days pay 460.07.  The separate holiday top-up is 65.22 - 46.01 = 19.21;
  with Monday rest the 1st joins the 4th: 130.44 - round(2 x 46.0071)
  = 38.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import Weekday, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ALL_SAINTS = date(2026, 11, 1)
_MONTH = Decimal("1695.69")
_PAY = {MAIN: _MONTH, SMALL: Decimal("1688.98")}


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


def _parts(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _sick(
    first: date, last: date, rest: Weekday, ccnl: str = MAIN
) -> tuple[dict[str, str], set[str]]:
    base = InpsSicknessBase(
        theoretical_pay=_PAY[ccnl], recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode(
        "s", first, last, inps_recognized=True, inps_base=base, prior_worked_days=200
    )
    result = run(
        "regular",
        11,
        ccnl=ccnl,
        events=(episode,),
        weekly_rest_day=rest,
        employment={"category": WorkerCategory.OPERAIO},
    )
    return _parts(result), {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("ccnl", "deducted", "inps", "employer"),
    [
        (MAIN, "521.75", "306.09", "124.76"),
        (SMALL, "519.69", "304.88", "124.27"),
    ],
)
def test_the_holiday_of_a_sick_worker_is_a_whole_day(
    ccnl: str, deducted: str, inps: str, employer: str
) -> None:
    """C. 4: nothing is missing any more, and the run says nothing."""
    parts, codes = _sick(date(2026, 10, 26), date(2026, 11, 10), Weekday.MONDAY, ccnl)

    assert parts == {"abs": deducted, "inps": inps, "intg": employer}
    assert not {c for c in codes if c.startswith("sunday_holiday")}


@pytest.mark.parametrize(
    ("rest", "waiting", "employer"),
    [(Weekday.SUNDAY, "195.66", "19.54"), (Weekday.MONDAY, "130.44", "68.45")],
)
def test_the_sunday_is_a_day_of_the_sickness(
    rest: Weekday, waiting: str, employer: str
) -> None:
    """Six days either way; INPS pays Thursday to Saturday in both."""
    parts, _ = _sick(date(2026, 11, 9), date(2026, 11, 15), rest)

    assert parts == {
        "abs": "391.31",
        "crnz": waiting,
        "inps": "114.79",
        "intg": employer,
    }


@pytest.mark.parametrize(
    ("rest", "employer"), [(Weekday.SUNDAY, "19.21"), (Weekday.MONDAY, "38.43")]
)
def test_the_holiday_of_an_injured_worker(rest: Weekday, employer: str) -> None:
    """The 1st joins the 4th when the Sunday is a working day."""
    hurt = WorkInjuryEvent(date(2026, 10, 26), date(2026, 11, 10))
    parts = _parts(run("regular", 11, events=(hurt,), weekly_rest_day=rest))

    assert (parts["abs"], parts["inail"]) == ("521.75", "460.07")
    assert parts["intg"] == employer
