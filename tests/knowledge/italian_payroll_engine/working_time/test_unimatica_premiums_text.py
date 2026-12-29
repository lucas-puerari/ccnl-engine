"""Informatica PMI (Unimatica): who has another premium at night and on Sunday.

Art. 36, table from 1 January 2022 (renewal of 9 March 2021, pp. 11-12):
"Maggiorazione straordinario notturno e festivo 55%", "per i lavoratori addetti
a turno notturno: a) lavoro notturno 61% b) lavoro festivo 61%", "Discontinui
notturno 15%".  Art. 41 of the printed edition (p. 90): "Per i lavoratori
discontinui, intendendosi per tali i guardiani, gli autisti, i custodi ed i
portieri [...] in caso di prestazione domenicale la retribuzione oraria dovuta
sarà maggiorata del 15%".

Hired in 2020, March 2026, a month over 169:

- level 5, 2,065.18 + 40.29 = 2,105.47, an hour 12.4584: three hours of
  overtime at 1.55 are 57.93, at 1.61 are 60.17;
- level 9, 1,555.04 + 35.64 = 1,590.68, an hour 9.4123: eight hours at 55% are
  41.41, at 15% are 11.29.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_HOURS = Decimal(8)
_SUNDAY = HolidayWorkEvent(date(2026, 3, 8), hours=_HOURS, kind=HolidayWorkKind.SUNDAY)
_NIGHT = NightShiftEvent(date(2026, 3, 10), hours=_HOURS)
_OPERAIO = WorkerCategory.OPERAIO


def _run(event: WorkEvent, level: str, **worker: object) -> PeriodResult:
    return commercio_run(
        event,
        ccnl_id="informatica-pmi-unimatica",
        level_code=level,
        **worker,  # type: ignore[arg-type]
    )


def _paid(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if "_evt0" in i.item_id)
    return item.amount


@pytest.mark.parametrize(
    "kind",
    [OvertimeKind.NIGHT, OvertimeKind.HOLIDAY, OvertimeKind.NIGHT_HOLIDAY],
    ids=lambda k: k.value,
)
@pytest.mark.parametrize(
    ("on_shifts", "amount", "told"),
    [
        pytest.param(None, "57.93", True, id="not-stated"),
        pytest.param(False, "57.93", False, id="not-on-shifts"),
        pytest.param(True, "60.17", False, id="night-shift-staff"),
    ],
)
def test_the_overtime_of_the_staff_of_a_night_shift(
    kind: OvertimeKind, on_shifts: bool | None, amount: str, told: bool
) -> None:
    """61% for them; unstated, 55% with a notice that does not block."""
    event = OvertimeEvent(
        date(2026, 3, 10), hours=Decimal(3), kind=kind, in_periodic_shift=on_shifts
    )
    result = _run(event, "5", category=WorkerCategory.IMPIEGATO)
    notices = [i for i in result.issues if i.code == "overtime_shift_status_unknown"]

    assert _paid(result) == Decimal(amount)
    assert bool(notices) is told
    assert not any(i.blocks for i in notices)


@pytest.mark.parametrize("event", [_SUNDAY, _NIGHT], ids=["sunday", "night"])
@pytest.mark.parametrize(
    ("roles", "amount"),
    [
        pytest.param(frozenset(), "41.41", id="another-operaio"),
        pytest.param(frozenset({"discontinuo"}), "11.29", id="guard"),
    ],
)
def test_the_sunday_and_the_night_of_a_guard(
    event: WorkEvent, roles: frozenset[str], amount: str
) -> None:
    """15% for the guards, custodians and porters, 55% for the others."""
    result = _run(event, "9", category=_OPERAIO, roles=roles)

    assert _paid(result) == Decimal(amount)


@pytest.mark.parametrize("event", [_SUNDAY, _NIGHT], ids=["sunday", "night"])
@pytest.mark.parametrize(
    ("level", "category", "amount"),
    [
        pytest.param("9", WorkerCategory.IMPIEGATO, "41.41", id="impiegato"),
        pytest.param("5", _OPERAIO, "54.82", id="operaio-of-another-level"),
    ],
)
def test_the_role_is_asked_only_where_the_guards_are(
    event: WorkEvent, level: str, category: WorkerCategory, amount: str
) -> None:
    """The classification has them among the operai of the levels 7 and 9."""
    result = _run(event, level, category=category, roles=None)

    assert _paid(result) == Decimal(amount)
