"""Logistica arts. 9, 10, 12, 59, 69 and 70: flexible hours, Saturday, Sunday, rest.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 9 c. 16 (pp. 28-29), the hours of the four-month calendars: "una
  maggiorazione pari al 20% della paga oraria globale"; art. 59 c. 4 (p. 84),
  the yearly flexibility of the section one: "una quota pari al 17%"; art. 69
  c. 4 (p. 92), the section two: "la maggiorazione del 25%"; art. 70 c. 3
  (p. 93), its monthly shifts: "oltre la 40a [...] la maggiorazione del 17%".
  The hours are balanced by the calendar: the premium alone;
- art. 9 c. 2 (p. 27), a week over six days: the Saturday "con la
  maggiorazione del 20%", the Sunday "con la maggiorazione del 35%";
- art. 10 c. 3 (p. 30), a rest moved without the notice: "una maggiorazione
  del 40%" for the day "in cui avrebbe dovuto avere il riposo";
- art. 12 c. 2 (p. 38), the magazzini generali within a port: the night runs
  20:00-24:00 and 1:00-5:00, at the night rates of c. 4 (25%, 15% in shifts,
  20% the guardiano);
- cooperative section, art. 9 c. 4 (p. 98): "le ore eccedenti le 504 nel
  trimestre saranno pagate con la retribuzione ordinaria maggiorata del 30%".

Level 3, June 2026: 1,916.84 of minimo and 30.00 of EPA over 168 are
11.588333 an hour (the EDR of 2021 is out).  Ten hours are 115.8833: 23.18 at
20%, 19.70 at 17%, 28.97 at 25%, 150.65 paid at 130%.  Six hours are 69.53:
13.91 at 20%, 24.34 at 35%, 27.81 at 40%. Eight night hours of
a Sunday with compensatory rest at 50% (art. 12 c. 4) are 46.35.  Four hours
of port night are 46.3533: 11.59 at 25%, 6.95 at 15%, 9.27 at 20%.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_LOGISTICA = "logistica-trasporto-confetra"

_SATURDAY = date(2026, 6, 13)
_SUNDAY = date(2026, 6, 14)
_TUESDAY = date(2026, 6, 9)
_FLEXIBLE = OvertimeEvent(_TUESDAY, Decimal(10), kind=OvertimeKind.MULTIWEEK)
_WORKER = Employment(
    ccnl_id=_LOGISTICA,
    level_code="3",
    seniority=new_hire(2026),
    roles=frozenset(),
    tfr_fund=no_tfr_fund(2026),
    tfr_treasury_fund=False,
    contract_type=Permanent(),
    pension_fund=NoPensionFund(),
)


def _paid(event: WorkEvent, role: str | None = None) -> Decimal:
    """Return what ``event`` adds to the gross of June 2026.

    Returns:
        The gross with the event less the gross of the plain month.
    """
    worker = replace(_WORKER, roles=frozenset({role} if role else ()))
    plain = regular_period(employment=worker, month=6)
    return (
        regular_period(employment=worker, month=6, events=(event,)).period_gross
        - plain.period_gross
    )


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_four_month_calendars_pay_twenty_percent() -> None:
    """Art. 9 c. 16: 10 hours at 20%, 23.18, the hours in the monthly pay."""
    assert _paid(_FLEXIBLE) == Decimal("23.18")


def test_the_yearly_flexibility_of_section_one_pays_seventeen_percent() -> None:
    """Art. 59 c. 4: 10 hours at 17%, 19.70, in the month of the hours."""
    assert _paid(_FLEXIBLE, "flessibilita_sezione_prima") == Decimal("19.70")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_flexibility_of_section_two_pays_twenty_five_percent() -> None:
    """Art. 69 c. 4: 10 hours at 25%, 28.97."""
    assert _paid(_FLEXIBLE, "flessibilita_sezione_seconda") == Decimal("28.97")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_monthly_shifts_of_section_two_pay_seventeen_percent() -> None:
    """Art. 70 c. 3: 10 hours over the 40th of a week at 17%, 19.70."""
    assert _paid(_FLEXIBLE, "turni_mensili_sezione_seconda") == Decimal("19.70")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_flexible_hours_ask_for_the_roles() -> None:
    """The four regimes pay differently: unstated roles block the event."""
    worker = replace(_WORKER, roles=None)

    with pytest.raises(MissingRequiredFactError, match=r"Employment\.roles"):
        regular_period(employment=worker, month=6, events=(_FLEXIBLE,))


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_saturday_of_a_six_day_week_pays_twenty_percent() -> None:
    """Art. 9 c. 2: six ordinary hours at 20%, 13.91."""
    event = HolidayWorkEvent(
        _SATURDAY, hours=Decimal(6), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )

    assert _paid(event) == Decimal("13.91")


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("service", "amount"),
    [("orario_sei_giorni", "24.34"), (None, "13.91")],
    ids=["six-days", "five-days"],
)
def test_the_sunday_of_a_six_day_week_pays_thirty_five_percent(
    service: str | None, amount: str
) -> None:
    """Art. 9 c. 2: 35% on the six-day week; art. 12 c. 4: 20% for the others."""
    event = HolidayWorkEvent(
        _SUNDAY, hours=Decimal(6), kind=HolidayWorkKind.SUNDAY, service=service
    )

    assert _paid(event) == Decimal(amount)


@pytest.mark.census("logistica-trasporto-confetra")
def test_six_sunday_night_hours_round_the_premium_once() -> None:
    """Art. 12 c. 4: (1,916.84 + 30.00) x 6 x 50% / 168 = 34.765."""
    event = HolidayWorkEvent(
        _SUNDAY, hours=Decimal(6), kind=HolidayWorkKind.NIGHT_SUNDAY
    )

    assert _paid(event) == Decimal("34.77")


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_rest_moved_without_notice_pays_forty_percent() -> None:
    """Art. 10 c. 3: six hours on the day of the missed rest, 27.81."""
    event = HolidayWorkEvent(
        _SUNDAY,
        hours=Decimal(6),
        kind=HolidayWorkKind.REST_DAY,
        service="riposo_spostato",
    )

    assert _paid(event) == Decimal("27.81")


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("event", "role", "amount"),
    [
        (NightShiftEvent(_TUESDAY, hours=Decimal(4)), None, "11.59"),
        (
            ShiftWorkEvent(_TUESDAY, hours=Decimal(4), kind=ShiftKind.NIGHT),
            None,
            "6.95",
        ),
        (NightShiftEvent(_TUESDAY, hours=Decimal(4)), "guardiano", "9.27"),
    ],
    ids=["outside-shifts", "in-shifts", "guardiano"],
)
def test_the_night_of_a_port_warehouse_takes_the_night_rates(
    event: WorkEvent, role: str | None, amount: str
) -> None:
    """Art. 12 c. 2: the caller states the four hours of 20:00-24:00 as night."""
    assert _paid(event, role) == Decimal(amount)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_hours_over_504_a_quarter_pay_one_hundred_and_thirty_percent() -> None:
    """Cooperative section, art. 9 c. 4: 10 hours past the 504, 150.65."""
    event = OvertimeEvent(date(2026, 6, 30), Decimal(10))

    assert _paid(event) == Decimal("150.65")


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("kind", "hours", "amount"),
    [
        (HolidayWorkKind.SUNDAY, 6, "13.91"),
        (HolidayWorkKind.NIGHT_SUNDAY, 8, "46.35"),
    ],
    ids=["day", "night"],
)
def test_the_sunday_with_compensatory_rest(
    kind: HolidayWorkKind, hours: int, amount: str
) -> None:
    """Art. 12 c. 4: 20% by day and 50% by night."""
    event = HolidayWorkEvent(_SUNDAY, hours=Decimal(hours), kind=kind)

    assert _paid(event) == Decimal(amount)
