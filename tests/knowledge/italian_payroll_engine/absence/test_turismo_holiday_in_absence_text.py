"""Turismo art. 127 cc. 1 and 4, 2010 scan pp. 122-123.

"A tutto il personale assente nelle giornate di festività, per riposo
settimanale, per malattia, infortunio, dovrà essere corrisposta una giornata
di retribuzione contrattuale senza alcuna maggiorazione."  A day of level 4
in the spring of 2026: 1,660.69 / 26 = 63.87 (small hotels 1,653.98 / 26 =
63.61).

- Sick from Friday 3 to Monday 6 April 2026, Easter Monday: the fourth day,
  75% for art. 228, is a whole day.
- Hurt on Thursday 2 April, absent to the 6th: the INAIL indemnity of the
  Monday, 60% of its own daily pay, is brought to a whole day.
- Sick from Monday 16 to Thursday 19 March, the patron saint day of the
  town, on the list of c. 1 ("Patrono della Città").  The indemnity of INPS
  and the share of the employer are each rounded: 37.47 + 26.40 = 63.87;
  small hotels 37.32 + 26.30 = 63.62.
- 4 October, a holiday from 2026 (L. 151/2025), is not on that closed list
  ("sono le seguenti"): the day stays at the share of the sickness.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_BASE = {MAIN: Decimal("1660.69"), SMALL: Decimal("1653.98")}
_EASTER = (date(2026, 4, 3), date(2026, 4, 6))
_PATRON = (date(2026, 3, 16), date(2026, 3, 19))
_DAY = {MAIN: Decimal("63.87"), SMALL: Decimal("63.61")}


def _absent(ccnl: str, month: int, event: WorkEvent) -> PeriodResult:
    return run(
        "regular",
        month,
        ccnl=ccnl,
        events=(event,),
        employment={"category": WorkerCategory.OPERAIO},
        employer={"patron_saint_day": "03-19"},
    )


def _sick(ccnl: str, first: date, last: date) -> SicknessEpisode:
    base = InpsSicknessBase(
        theoretical_pay=_BASE[ccnl], recurring_annual=Decimal(0), paid_days=26
    )
    return SicknessEpisode("s", first, last, inps_recognized=True, inps_base=base)


def _paid(result: PeriodResult, *suffixes: str) -> Decimal:
    """Return what the insurer and the employer pay past the waiting days.

    Returns:
        The sum of the items whose id ends with one of ``suffixes``.
    """
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith(suffixes)),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl", "first", "last", "day"),
    [
        (MAIN, *_EASTER, "63.87"),
        (MAIN, *_PATRON, "63.87"),
        (SMALL, *_EASTER, "63.61"),
        (SMALL, *_PATRON, "63.62"),
    ],
    ids=[f"{c}-{h}" for c in (MAIN, SMALL) for h in ("easter-monday", "patron-saint")],
)
def test_a_holiday_in_a_sickness_is_a_whole_day(
    ccnl: str, first: date, last: date, day: str
) -> None:
    """The fourth day of the sickness, a holiday, reaches one twenty-sixth."""
    result = _absent(ccnl, first.month, _sick(ccnl, first, last))

    assert _paid(result, "_inps", "_intg") == Decimal(day)


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_a_holiday_in_a_work_injury_is_a_whole_day(ccnl: str) -> None:
    """The INAIL indemnity of Easter Monday is brought to one twenty-sixth."""
    injury = WorkInjuryEvent(date(2026, 4, 2), date(2026, 4, 6))
    result = _absent(ccnl, 4, injury)

    assert _paid(result, "_inail", "_intg") == _DAY[ccnl]


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_the_list_of_the_clause_covers_no_other_holiday(ccnl: str) -> None:
    """Both rules leave 4 October out and take the patron saint day in."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    for rule in (work.sickness_rules.holiday, work.insured_absence.injury.holiday):
        assert rule is not None
        assert rule.excluded_days == ("10-04",)
        assert rule.includes_patron_saint
        assert rule.gross_basis
