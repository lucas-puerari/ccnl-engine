"""Art. 127 c. 4, 2010 scan p. 123 (OCR corrected).

"A tutto il personale assente nelle giornate di festività, per riposo
settimanale, per malattia, infortunio, dovrà essere corrisposta una giornata
di retribuzione contrattuale senza alcuna maggiorazione."  Rest day
Saturday, 25 April 2026: 1,660.69 / 26 = 63.87 in addition to the monthly
wage; with the rest on Sunday, the Saturday holiday is a working day that
falls in the monthly pay (c. 3) and pays nothing more.

The list of c. 1 ends with the "Patrono della Città": 29 June 2026 with the
rest on Monday, 13 September with the rest on Sunday, 1,695.69 / 26 = 65.22
(small hotels 1,688.98 / 26 = 64.96).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("rest", "amounts"),
    [(Weekday.SATURDAY, ["63.87"]), (Weekday.SUNDAY, [])],
    ids=["rest-on-the-holiday", "rest-on-another-day"],
)
def test_a_holiday_on_the_weekly_rest_pays_one_day(
    rest: Weekday, amounts: list[str]
) -> None:
    """25 April on the weekly rest day: one unmagnified daily quota."""
    result = run("regular", 4, weekly_rest_day=rest)
    paid = [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]

    assert paid == [Decimal(a) for a in amounts]


def _quotas(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]


@pytest.mark.parametrize(
    ("ccnl", "day"), [(MAIN, "65.22"), (SMALL, "64.96")], ids=[MAIN, SMALL]
)
@pytest.mark.parametrize(
    ("month", "patron", "rest"),
    [(6, "06-29", Weekday.MONDAY), (9, "09-13", Weekday.SUNDAY)],
    ids=["monday", "sunday"],
)
def test_the_patron_saint_on_the_weekly_rest_pays_one_day(
    ccnl: str, day: str, month: int, patron: str, rest: Weekday
) -> None:
    """The Patrono della Città of c. 1; nothing when the rest is another day."""
    other = Weekday.TUESDAY if month == 9 else Weekday.SUNDAY

    def quotas(on: Weekday) -> list[Decimal]:
        saint = {"patron_saint_day": patron}
        return _quotas(
            run("regular", month, ccnl=ccnl, weekly_rest_day=on, employer=saint)
        )

    assert quotas(rest) == [Decimal(day)]
    assert quotas(other) == []


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_the_fourth_of_october_is_not_in_the_list(ccnl: str) -> None:
    """A Sunday in 2026, holiday by L. 151/2025: c. 1 does not name it."""
    assert _quotas(run("regular", 10, ccnl=ccnl)) == []
