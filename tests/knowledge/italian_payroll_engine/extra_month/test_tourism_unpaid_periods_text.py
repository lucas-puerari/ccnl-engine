"""Hotels: the extra months leave out the periods of absence without pay.

- Turismo Federalberghi, agreement of 5 July 2024, art. 160 c. 3 (p. 45):
  "Dall'ammontare della tredicesima mensilità saranno detratti i ratei relativi
  ai periodi di assenza dal lavoro non retribuiti per una delle cause previste
  dal presente Contratto"; art. 161 c. 5 (p. 46) sends the quattordicesima
  there.
- Industria turistica, text of 14 November 2016, art. 116 c. 3 (PDF p. 123), the
  same words, and art. 117 c. 5 (p. 124).
- Both count a month worked in part in twenty-sixths of a rateo (art. 160 c. 2;
  art. 116 c. 2): each day absent takes one off, in February as in July.

Level 4 of a hotel, 1,695.69 a month (small hotels 1,688.98), C2 of the
Industria turistica 1,706.59; a rateo is a twelfth, 141.31, 140.75 and 142.22:

- the whole of April: 11/12, 1,554.38, 1,548.23 and 1,564.37;
- from the 1st to the 15th, thirteen days: 11/12 + 13/26, 1,625.04, 1,618.61
  and 1,635.48;
- Monday to Friday, five days: 1,668.52, 1,661.91 and 1,679.24;
- a day of April or of February: 1,690.26, 1,683.57 and 1,701.12;
- a day of July is in the next quattordicesima;
- an hour leaves the day worked.

Who works from January to the end of May 2026 in a hotel has 5/12, 706.54; without
pay the whole of April 4/12, 565.23; without the 8th 4 + 25/26 twelfths, 701.10.
The leave is in no event of May: the state of the months before records it.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.extra_month.unpaid_period_cases import (
    FEBRUARY,
    HALF,
    HOUR,
    JULY,
    MONTH,
    STRIKE,
    WEEK,
    absent,
    extra_months,
    last_ratei,
)

_HOTEL = "turismo-federalberghi"
_SMALL = "turismo-federalberghi-alberghi-minori"
_INDUSTRY = "industria-turistica-federturismo"
_BOTH = ("thirteenth", "fourteenth")


@pytest.mark.parametrize(
    ("ccnl", "level", "whole", "amounts"),
    [
        pytest.param(
            _HOTEL,
            "4",
            "1695.69",
            ("1554.38", "1625.04", "1668.52", "1690.26"),
            marks=pytest.mark.census("turismo-federalberghi"),
            id=_HOTEL,
        ),
        pytest.param(
            _SMALL,
            "4",
            "1688.98",
            ("1548.23", "1618.61", "1661.91", "1683.57"),
            marks=pytest.mark.census("turismo-federalberghi-alberghi-minori"),
            id=_SMALL,
        ),
        pytest.param(
            _INDUSTRY,
            "C2",
            "1706.59",
            ("1564.37", "1635.48", "1679.24", "1701.12"),
            marks=pytest.mark.census("industria-turistica-federturismo"),
            id=_INDUSTRY,
        ),
    ],
)
def test_each_day_without_pay_takes_a_twenty_sixth(
    ccnl: str, level: str, whole: str, amounts: tuple[str, str, str, str]
) -> None:
    """The caller states the absence alone, the clause takes its days off."""
    month, half, week, day = amounts
    assert extra_months(ccnl, level, MONTH) == (month, month)
    assert extra_months(ccnl, level, HALF) == (half, half)
    assert extra_months(ccnl, level, WEEK) == (week, week)
    assert extra_months(ccnl, level, STRIKE) == (day, day)
    assert extra_months(ccnl, level, FEBRUARY) == (day, day)
    assert extra_months(ccnl, level, JULY) == (whole, day)
    assert extra_months(ccnl, level, HOUR) == (whole, whole)


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize("suspends", [True, False])
def test_the_words_decide_whatever_the_caller_states(*, suspends: bool) -> None:
    """A leave stated as suspending the accrual, or not, costs the same day."""
    day = absent(STRIKE.event_date, STRIKE.event_date, 8, suspends=suspends)

    assert extra_months(_HOTEL, "4", day) == ("1690.26", "1690.26")


@pytest.mark.census("turismo-federalberghi")
def test_the_end_pays_the_ratei_without_the_april_leave() -> None:
    """Months run one by one take off a leave of an earlier month."""
    assert last_ratei(_HOTEL) == dict.fromkeys(_BOTH, Decimal("706.54"))
    assert last_ratei(_HOTEL, MONTH) == dict.fromkeys(_BOTH, Decimal("565.23"))
    assert last_ratei(_HOTEL, STRIKE) == dict.fromkeys(_BOTH, Decimal("701.10"))
