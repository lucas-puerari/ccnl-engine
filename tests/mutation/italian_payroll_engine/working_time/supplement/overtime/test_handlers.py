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
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.supplement.models import SupplementBand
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


@pytest.mark.parametrize(
    ("day", "sector", "rate"),
    [
        (date(2027, 6, 30), None, "1.6875"),
        (date(2027, 7, 1), None, "1.9375"),
        (date(2027, 7, 1), "fibre", "0.75"),
    ],
)
def test_the_rate_of_the_day(day: date, sector: str | None, rate: str) -> None:
    """13.50, 15.50 and 6 EUR over eight hours."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    supplements = (
        rules.subsector_rules[sector].time_supplements
        if sector
        else rules.time_supplements
    )
    assert supplements is not None
    (band,) = (b for b in supplements.supplement_bands if b.code == _CODE)

    assert band.rate.value_at(day) == Decimal(rate)


@pytest.mark.parametrize("change", [{"added": False}, {"fixed_per_hour": False}])
def test_only_an_added_amount_per_hour_is_paid_on_overtime(
    change: dict[str, bool],
) -> None:
    """A percentage or the band of the work has its own overtime bands."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.supplement_bands
    (band,) = (b for b in bands if b.code == _CODE)

    with pytest.raises(ValidationError):
        SupplementBand.model_validate({**band.model_dump(), **change})
