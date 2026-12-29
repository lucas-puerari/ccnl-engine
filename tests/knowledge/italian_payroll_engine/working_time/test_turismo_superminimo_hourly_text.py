"""Turismo Federalberghi: a superminimo in the hourly pay.

CCNL Turismo of 20 February 2010, pages read on the images:

- art. 148 c. 1 (p. 134): 'Di norma, la retribuzione del lavoratore è distinta
  nelle seguenti voci', and none of the four names a superminimo;
- art. 150 (p. 134): 'La retribuzione giornaliera si ottiene dividendo la
  retribuzione mensile per ventisei';
- art. 151 (p. 135): 'La retribuzione oraria si ottiene dividendo la
  retribuzione per: [...] 172 per il personale con orario normale di quaranta
  ore settimanali';
- art. 126 c. 1 (pp. 121-122): the ordinary hours of a Sunday take 'dieci per
  cento della quota oraria della paga base e della contingenza'.

The words do not settle it: the superminimo is in, by the general criterion.
Art. 126 names its own base, so there the superminimo stays out.

Hand oracle, August 2026, a level 4 with a superminimo of 100.00 a month:

- hotels, 1,695.69 + 100.00 = 1,795.69; small hotels, 1,688.98 + 100.00
  = 1,788.98;
- ten hours of overtime by day, x 1.30: 135.72 and 135.21; on the holiday of
  15 August, x 1.50: 156.60 and 156.02;
- eight ordinary hours of a Sunday, x 0.10: 1,695.69 / 172 x 0.8 = 7.89 and
  1,688.98 / 172 x 0.8 = 7.86;
- an unpaid day, 1,795.69 / 26 = 69.07 and 1,788.98 / 26 = 68.81;
- the cap of a fine, three hours: 1,795.69 / 172 x 3 = 31.32 and
  1,788.98 / 172 x 3 = 31.20.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import IndividualElement, Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

_EMPLOYMENT = {
    "individual_elements": (IndividualElement("superminimo", Decimal(100)),),
}


@pytest.mark.parametrize(
    ("ccnl", "kind", "day", "due"),
    [
        (MAIN, OvertimeKind.WEEKDAY, date(2026, 8, 11), "135.72"),
        (MAIN, OvertimeKind.HOLIDAY, date(2026, 8, 15), "156.60"),
        (SMALL, OvertimeKind.WEEKDAY, date(2026, 8, 11), "135.21"),
        (SMALL, OvertimeKind.HOLIDAY, date(2026, 8, 15), "156.02"),
    ],
)
def test_the_superminimo_is_in_the_hour_and_in_its_premium(
    ccnl: str, kind: OvertimeKind, day: date, due: str
) -> None:
    """Ten hours of overtime of a level 4 with 100.00 a month."""
    result = run(
        "regular",
        8,
        ccnl=ccnl,
        employment=_EMPLOYMENT,
        events=(OvertimeEvent(day, Decimal(10), kind=kind),),
    )

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize(("ccnl", "due"), [(MAIN, "7.89"), (SMALL, "7.86")])
def test_the_premium_of_a_sunday_is_on_the_paga_base_alone(ccnl: str, due: str) -> None:
    """Eight ordinary hours of Sunday 9 August, the rest on a Saturday."""
    work = HolidayWorkEvent(
        date(2026, 8, 9), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )
    result = run(
        "regular",
        8,
        ccnl=ccnl,
        employment=_EMPLOYMENT,
        weekly_rest_day=Weekday.SATURDAY,
        events=(work,),
    )

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize(("ccnl", "due"), [(MAIN, "69.07"), (SMALL, "68.81")])
def test_an_unpaid_day_takes_its_share_of_the_superminimo(ccnl: str, due: str) -> None:
    """The deduction is a twenty-sixth of the whole month, against the worker."""
    result = run(
        "regular",
        8,
        ccnl=ccnl,
        employment=_EMPLOYMENT,
        events=(AbsenceEvent(date(2026, 8, 11), Decimal(8), working_days=1),),
    )

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize(("ccnl", "cap"), [(MAIN, "31.32"), (SMALL, "31.20")])
def test_the_cap_of_a_fine_counts_the_superminimo(ccnl: str, cap: str) -> None:
    """A fine at the cap passes; a cent more has the notice."""
    codes = []
    for fine in (Decimal(cap), Decimal(cap) + Decimal("0.01")):
        result = run(
            "regular",
            8,
            ccnl=ccnl,
            employment=_EMPLOYMENT,
            events=(DisciplinaryFineEvent(date(2026, 8, 11), fine),),
        )
        codes.append({i.code for i in result.issues})

    assert "disciplinary_fine_above_cap" not in codes[0]
    assert "disciplinary_fine_above_cap" in codes[1]
