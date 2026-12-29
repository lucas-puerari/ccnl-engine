"""Logistica arts. 11, 59 and 76: travel, flexible hours and calls.

Testo unico of 25 September 2025 (PDF 99d743d09249), June 2026.  Level 3 has
1,946.84 of minimo and EPA, C3 2,021.61: an hour, 1/168, is 11.588333 and
12.033393, and a day of the Sezione seconda, 1/26, is 74.878462.

- art. 59 c. 4 (p. 84): 17% of the hour in the month of the flexible work: ten
  hours of a driver are 20.46;
- c. 6: the hours not recovered at the end of the employment are paid, 115.88
  for ten, with the overtime premium less the 17%: 13% by day (15.06), 33% at
  night and on the sixth day (38.24), 48% on a holiday (55.62), 58% on a
  holiday at night (67.21); a driver 120.33 and 15.64, 39.71, 57.76, 69.79;
- art. 11 c. 3 (p. 31): the travel as a passenger and the wait of a second
  driver past the ordinary hours count for half: ten hours are 60.17;
- art. 76 (p. 95), Sezione seconda: 25.82 a month to who must be found; the
  impiegato called at night or on a holiday has at least half a day, 37.44,
  under four hours and the whole day over them.  Two hours are worth 23.18 and
  leave 14.26, five 57.94 and leave 16.94; seven, 81.12, leave nothing.  The
  operaio called for no work has two hours, 23.18, a driver 24.07.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_STAFF = ("logistica-trasporto-confetra", "3", WorkerCategory.IMPIEGATO)
_OPERAIO = ("logistica-trasporto-confetra", "3", WorkerCategory.OPERAIO)
_DRIVER = ("logistica-trasporto-confetra-viaggiante", "C3", WorkerCategory.OPERAIO)
_DAY = date(2026, 6, 10)

type _Worker = tuple[str, str, WorkerCategory]


def _paid(
    worker: _Worker,
    *events: WorkEvent,
    legacy: bool = False,
    role: str | None = None,
) -> list[str]:
    """Run June 2026.

    Returns:
        The amounts of the events, or of the on-call allowance.
    """
    ccnl_id, level, category = worker
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                seniority=new_hire(2026),
                roles=frozenset({role} if role else ()),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
            facts=PeriodFacts(events=events),
        )
    )
    return [
        str(i.amount)
        for i in result.pay_items
        if "evt" in i.item_id or "REPERIBILITA" in i.item_id
    ]


def _hours(service: str, hours: int, kind: ShiftKind = ShiftKind.DAY) -> WorkEvent:
    return ShiftWorkEvent(_DAY, hours=Decimal(hours), kind=kind, service=service)


def _not_recovered(worker: _Worker) -> dict[str, list[str]]:
    """Pay ten hours of each kind the worker's CCNL prices.

    Returns:
        The premium and the hours, by the kind of the hours.
    """
    name = "flessibilita_non_recuperate"
    kinds = [
        ("", ShiftKind.DAY),
        ("_notturne", ShiftKind.NIGHT),
        ("_festive", ShiftKind.DAY),
        ("_notturne_festive", ShiftKind.NIGHT),
    ]
    if worker is not _DRIVER:
        kinds.append(("_sesto_giorno", ShiftKind.DAY))
    return {end: _paid(worker, _hours(name + end, 10, kind)) for end, kind in kinds}


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_flexible_hours_not_recovered() -> None:
    """Ten hours at level 3."""
    assert _not_recovered(_STAFF) == {
        "": ["15.06", "115.88"],
        "_notturne": ["38.24", "115.88"],
        "_festive": ["55.62", "115.88"],
        "_notturne_festive": ["67.21", "115.88"],
        "_sesto_giorno": ["38.24", "115.88"],
    }


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_flexible_hours_of_a_driver() -> None:
    """Ten hours at C3: the 17% of the month, then what is left at the end."""
    flexible = OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.MULTIWEEK)
    assert _paid(_DRIVER, flexible) == ["20.46"]
    assert _not_recovered(_DRIVER) == {
        "": ["15.64", "120.33"],
        "_notturne": ["39.71", "120.33"],
        "_festive": ["57.76", "120.33"],
        "_notturne_festive": ["69.79", "120.33"],
    }


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travel_past_the_ordinary_hours() -> None:
    """Ten hours at a half: 60.17."""
    assert _paid(_DRIVER, _hours("disponibilita_viaggio", 10)) == ["60.17"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_monthly_allowance_of_the_staff_on_call() -> None:
    """25.82 in the Sezione seconda alone."""
    assert _paid(_STAFF, legacy=True, role="reperibile") == ["25.82"]
    assert _paid(_STAFF, legacy=True) == []
    assert _paid(_STAFF, role="reperibile") == []


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_driver_of_the_warehouses_on_call() -> None:
    """25.82 a month, and two hours for a call without work: 24.07."""
    call = _hours("chiamata_senza_lavoro", 2)
    assert _paid(_DRIVER, call, legacy=True, role="reperibile") == ["25.82", "24.07"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_minimum_of_a_call_of_an_impiegato() -> None:
    """Two hours leave 14.26 to half a day, five 16.94 to a day, seven nothing."""
    short, long = "chiamata_fino_a_4_ore", "chiamata_oltre_4_ore"
    assert _paid(_STAFF, _hours(short, 2), legacy=True) == ["14.26"]
    assert _paid(_STAFF, _hours(long, 5), legacy=True) == ["16.94"]
    assert not sum(Decimal(a) for a in _paid(_STAFF, _hours(long, 7), legacy=True))


@pytest.mark.census("logistica-trasporto-confetra")
def test_an_operaio_called_for_no_work() -> None:
    """Two hours: 23.18."""
    call = _hours("chiamata_senza_lavoro", 2)
    assert _paid(_OPERAIO, call, legacy=True) == ["23.18"]
