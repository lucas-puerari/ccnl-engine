"""Chimica art. 9 H: the amount in cifra on the night overtime of a shift.

"Per il lavoro effettuato in turno notturno [...] per le prestazioni effettivamente
svolte": 13.50 EUR every eight hours, 15.50 from 1 July 2027, on an added night
shift too (declared reading).  "L'importo definito non ha riflesso alcuno su altri
istituti" and "è escluso dalla base di calcolo del trattamento di fine rapporto".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_O = OvertimeKind
_CODE = "CHIM_TURNO_NOTTURNO_CIFRA"
_CYCLE = frozenset({"turno_3x7"})


def _run(
    *events: WorkEvent,
    roles: frozenset[str] = _CYCLE,
    sector: str | None = None,
) -> PeriodResult:
    facts = {"category": "operaio", "roles": roles}
    return month(9, "D1", sector, events=events, employment=facts)


def _night(
    kind: OvertimeKind = _O.NIGHT,
    hours: int = 8,
    multiplier: str | None = None,
    *,
    banked: bool = False,
) -> OvertimeEvent:
    return OvertimeEvent(
        date(2026, 9, 10),
        Decimal(hours),
        kind=kind,
        multiplier=None if multiplier is None else Decimal(multiplier),
        weekly_hours_before=Decimal(40),
        banked=banked,
    )


def _amount(result: PeriodResult) -> Decimal | None:
    found = [d for d in result.decisions if d.inputs.get("band_code") == _CODE]
    assert len(found) <= 1
    return found[0].amount if found else None


@pytest.mark.parametrize(
    ("event", "role", "sector", "amount"),
    [
        (_night(), "turno_3x7", None, "13.50"),
        (_night(), "turno_2x7", None, "13.50"),
        (_night(), "turno_semicontinuo", None, "13.50"),
        (_night(), "due_turni", None, "13.50"),
        (_night(hours=6), "turno_3x7", None, "10.13"),
        (_night(_O.NIGHT_HOLIDAY), "turno_3x7", None, "13.50"),
        (_night(banked=True), "turno_3x7", None, "13.50"),
        (_night(), "turno_3x7", "fibre", "5.00"),
        (_night(), "turno_3x7", "abrasivi", None),
        (_night(), "orario_pluriperiodale", None, None),
        (_night(_O.WEEKDAY), "turno_3x7", None, None),
        (_night(_O.HOLIDAY), "turno_3x7", None, None),
        (_night(multiplier="1.50"), "turno_3x7", None, None),
    ],
)
def test_the_amount_of_the_night_shift(
    event: OvertimeEvent, role: str, sector: str | None, amount: str | None
) -> None:
    """On shifts, at night, when the caller does not price the event."""
    paid = _run(event, roles=frozenset({role}), sector=sector)

    assert _amount(paid) == (None if amount is None else Decimal(amount))


def test_the_amount_is_a_line_of_its_own_out_of_the_tfr() -> None:
    """Pay for the INPS and the taxes, nothing in the TFR base but the 0.50%.

    The overtime is stated at the same pay by the caller, who has no amount: the
    gross differs by 13.50, and the TFR by the 0.5% of it alone, 0.0675.
    """
    derived = _run(_night())
    items = {i.item_id: i.amount for i in derived.pay_items}
    (line,) = [k for k in items if k.endswith("_shift")]
    overtime = items[line.removesuffix("_shift")]
    stated = _run(
        OvertimeEvent(
            date(2026, 9, 10),
            Decimal(1),
            kind=_O.NIGHT,
            hourly_rate=overtime,
            multiplier=Decimal(1),
        )
    )

    assert items[line] == Decimal("13.50")
    assert derived.period_gross - stated.period_gross == Decimal("13.50")
    assert abs(_tfr(stated) - _tfr(derived) - Decimal("0.0675")) <= Decimal("0.01")


def _tfr(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "tfr" in i.item_id), Decimal(0))
