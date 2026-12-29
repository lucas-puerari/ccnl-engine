"""Lubrificanti e GPL artt. 9/10 B and C: the monthly indemnity of the shifts.

Text of 19 July 2018, PDF pp. 259-261: "per gli orari di tipo A (3x5 e 3x6) : 11,5%",
"di tipo B (2x7) : 10,5%", "di tipo C (2x5 e 2x6) : 4,5%"; on the 3x7 "una
maggiorazione unica del 18,50% sulla retribuzione mensile di fatto", which is
"esclusivamente [il] minimo mensile tabellare, gli aumenti di merito, le eventuali
altre eccedenze".
It is counted "nel trattamento corrisposto nelle ferie e nei casi di malattia e
infortunio" and "nella 13a e 14a mensilità in proporzione ai dodicesimi interi di
permanenza ai turni nell'anno di riferimento".

Level D, 2,485.00 from July 2026 and 2,425.00 in June: 18.5% is 459.73 and 448.63,
11.5% 285.78, 10.5% 260.93, 4.5% 111.83.  Art. 17 (p. 269) counts as a twelfth "le
frazioni di mese pari o superiori a 15 giorni".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any, TypedDict, Unpack

import pytest

from italian_payroll_engine.events import (
    LeaveTakenEvent,
    MaternityLeaveEvent,
    OvertimeEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import IndividualElement
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.chimica_cases import HIRED, month
from tests.knowledge.italian_payroll_engine.turismo_cases import amount as line

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_FIRST, _LAST = date(2026, 9, 7), date(2026, 9, 11)


class _Stated(TypedDict, total=False):
    """What a case states besides the shifts."""

    level: str
    kind: str
    events: tuple[WorkEvent, ...]
    employment: dict[str, Any]
    facts: dict[str, Any]


def _run(
    number: int,
    *roles: str,
    level: str = "D",
    kind: str = "regular",
    events: tuple[WorkEvent, ...] = (),
    hired: date = HIRED,
    ended: date | None = None,
    employment: dict[str, Any] | None = None,
    facts: dict[str, Any] | None = None,
) -> PeriodResult:
    return month(
        number,
        level,
        "lubrificanti",
        kind=kind,
        events=events,
        hired=hired,
        ended=ended,
        employment={"roles": frozenset(roles), **(employment or {})},
        facts=facts,
    )


def _more(number: int, role: str, **stated: Unpack[_Stated]) -> Decimal:
    """Return what the shifts add to the gross of the run.

    Returns:
        The run with the role less the run of a day worker.
    """
    return (
        _run(number, role, **stated).period_gross - _run(number, **stated).period_gross
    )


def _extra(result: PeriodResult) -> list[Decimal]:
    """Return the twelfths of the extra months the last run pays.

    Returns:
        The tredicesima, then the quattordicesima.
    """
    names = ("thirteenth", "fourteenth")
    return [line(result, f"extra_month_{n}_2026-09-regular") for n in names]


def _base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


@pytest.mark.parametrize(
    ("role", "amount", "june"),
    [
        ("turno_3x7", "459.73", "448.63"),
        ("turno_semicontinuo", "285.78", "278.88"),
        ("turno_2x7", "260.93", "254.63"),
        ("due_turni", "111.83", "109.13"),
    ],
    ids=["3x7", "3x5-3x6", "2x7", "2x5-2x6"],
)
def test_the_indemnity_of_each_cycle(role: str, amount: str, june: str) -> None:
    """In the month, in the tredicesima, in the quattordicesima and in the TFR."""
    assert _more(9, role) == Decimal(amount)
    assert _more(12, role, kind="thirteenth") == Decimal(amount)
    assert _more(6, role, kind="fourteenth") == Decimal(june)
    assert _base(_run(9, role)) - _base(_run(9)) == Decimal(amount)


def test_what_the_indemnity_is_measured_on() -> None:
    """With 100.00 of merit 2,585.00 x 18.5% = 478.23; Q1 675.62, without the EAR."""
    merit = IndividualElement(code="merito", monthly=Decimal(100))
    held = {"individual_elements": (merit,)}

    assert _more(9, "turno_3x7", employment=held) == Decimal("478.23")
    assert _more(9, "turno_3x7", level="Q1") == Decimal("675.62")


def test_of_two_roles_the_higher_is_paid() -> None:
    """A worker of both cycles has the 18.5% alone."""
    both = _run(9, "turno_3x7", "due_turni")

    assert both.period_gross == _run(9, "turno_3x7").period_gross


def test_the_hourly_base_leaves_it_out() -> None:
    """P. 259: two hours of overtime are the same with and without the shifts."""
    hours = (OvertimeEvent(_FIRST, Decimal(2)),)

    assert _more(9, "turno_3x7", events=hours) == Decimal("459.73")


@pytest.mark.parametrize(
    "event",
    [
        LeaveTakenEvent(_FIRST, LeaveBucket.FERIE, Decimal(5)),
        SicknessEpisode("a", _FIRST, _LAST, has_dependants=True),
        WorkInjuryEvent(_FIRST, _LAST),
    ],
    ids=["ferie", "sickness", "injury"],
)
def test_the_days_away_hold_it(event: WorkEvent) -> None:
    """The worker on shifts has the net of a month of work, rounding apart.

    The TFR base keeps the whole 459.73 (art. 42, p. 98: "indennità di turno").
    """
    away, day_work = _run(9, "turno_3x7", events=(event,)), _run(9, events=(event,))
    work = _run(9, "turno_3x7")

    assert abs(away.period_net - work.period_net) <= Decimal("0.03")
    assert _base(away) - _base(day_work) == Decimal("459.73")


def test_the_maternity_holds_it() -> None:
    """Art. 32 (p. 90): up to "il 100% della normale retribuzione globale di fatto"."""
    away = MaternityLeaveEvent(date(2026, 9, 1), date(2026, 9, 30))
    shifts, day_work = _run(9, "turno_3x7", events=(away,)), _run(9, events=(away,))

    assert shifts.period_net > day_work.period_net
    assert _base(shifts) - _base(day_work) == Decimal("459.73")


@pytest.mark.parametrize(
    ("number", "kind", "months", "amount"),
    [
        (12, "thirteenth", 6, "229.87"),
        (12, "thirteenth", 0, "0"),
        (12, "thirteenth", 12, "459.73"),
        (6, "fourteenth", 6, "224.32"),
        (6, "fourteenth", 0, "0"),
    ],
    ids=["half-13th", "no-13th", "whole-13th", "half-14th", "no-14th"],
)
def test_the_twelfths_on_shifts(
    number: int, kind: str, months: int, amount: str
) -> None:
    """Six months of twelve on shifts: 459.73 / 2 and 448.63 / 2."""
    facts = {f"{kind}_shift_months": months}

    assert _more(number, "turno_3x7", kind=kind, facts=facts) == Decimal(amount)


def test_the_last_month_pays_the_twelfths_of_both() -> None:
    """Ended on 30 September: nine twelfths and three of 2,944.73."""
    whole = _run(9, "turno_3x7", ended=date(2026, 9, 30))

    assert _extra(whole) == [Decimal("2208.55"), Decimal("736.18")]


def test_the_two_extra_months_have_their_own_months_on_shifts() -> None:
    """On shifts for three of the nine months of the year, and one from July.

    13th: 2,485.00 x 9/12 + 459.73 x 3/12 = 1,863.75 + 114.93.
    14th: 2,485.00 x 3/12 + 459.73 x 1/12 = 621.25 + 38.31.
    """
    months = {"thirteenth_shift_months": 3, "fourteenth_shift_months": 1}
    result = _run(9, "turno_3x7", ended=date(2026, 9, 30), facts=months)

    assert _extra(result) == [Decimal("1978.68"), Decimal("659.56")]


@pytest.mark.parametrize(
    ("hired", "amount"),
    [(date(2026, 7, 17), "1242.50"), (date(2026, 7, 18), "1035.42")],
    ids=["15-days", "14-days"],
)
def test_a_part_of_fifteen_days_is_a_twelfth(hired: date, amount: str) -> None:
    """Hired on 17 July, 15 days of the month: six twelfths of 2,485.00, else five."""
    paid = _run(12, kind="thirteenth", hired=hired)

    assert paid.period_gross == Decimal(amount)


@pytest.mark.parametrize(
    "kept",
    ["137.92", "229.87", "367.78", "459.73"],
    ids=["over-50", "over-53", "over-55", "over-55-25-years"],
)
def test_the_sum_kept_leaving_the_shifts(kept: str) -> None:
    """P. 260: 30, 50, 80 or 100% of 459.73, stated by the caller, pay of the month."""
    element = IndividualElement(code="uscita_turni", monthly=Decimal(kept))
    held = _run(9, employment={"individual_elements": (element,)})

    assert held.period_gross - _run(9).period_gross == Decimal(kept)
    assert _base(held) - _base(_run(9)) == Decimal(kept)
