"""Artisan bakeries: the pay of the relief bakers (turnisti panettieri).

Signed text of 6 June 2024, art. 21 quinquies, PDF p. 61 of the FLAI print: "Le
competenze dovute all'operaio turnista per la 13ª mensilità, l'indennità speciale,
le festività infrasettimanali e nazionali, le ferie e il TFR, comportano un compenso
aggiuntivo alle spettanze dovute per la prestazione di lavoro pari, in valori
globali, al 37% delle spettanze medesime".

Level A2, May 2026: 1,843.54 / 173 = 10.6563 an hour, 14.5991 with 37% of it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_DAY = date(2026, 5, 7)


def _may(level: str, *events: WorkEvent) -> PeriodResult:
    return run(
        "regular",
        5,
        ccnl="panificazione-artigianato-confartigianato",
        hired=date(2026, 5, 1),
        events=events,
        employment={
            "level_code": level,
            "category": WorkerCategory.OPERAIO,
            "contract_type": FixedTerm(),
            "roles": frozenset({"turnista_panettiere"}),
        },
        facts={"ordinary_hours_worked": ContributableHours(Decimal(40))},
    )


@pytest.mark.parametrize(
    ("level", "pay"),
    [
        pytest.param("A1", "623.53", id="A1"),
        pytest.param("A2", "583.97", id="A2"),
        pytest.param("A3", "534.72", id="A3"),
        pytest.param("A4", "506.62", id="A4"),
    ],
)
def test_forty_hours_with_the_37_percent(level: str, pay: str) -> None:
    """The tabellare of the level over 173, 40 hours, 37% more; no TFR, no leave."""
    result = _may(level)

    assert result.period_gross == Decimal(pay)
    assert amounts(result, "tfr") == [Decimal(0)]
    assert result.leave_balances == ()


def test_the_37_percent_is_on_the_nights_and_the_overtime_too() -> None:
    """Eight hours at night, 50%: 58.40; two of overtime, 130%: 37.96."""
    night = _may("A2", NightShiftEvent(_DAY, hours=Decimal(8)))
    overtime = _may("A2", OvertimeEvent(_DAY, Decimal(2)))

    assert amounts(night, "2026-05-regular_evt0") == [Decimal("58.40")]
    assert amounts(overtime, "2026-05-regular_evt0") == [Decimal("37.96")]


def test_the_month_is_taxed_on_the_pay_of_the_level() -> None:
    """A night adds its premium alone: the yearly income is that of the month."""
    plain, night = _may("A2"), _may("A2", NightShiftEvent(_DAY, hours=Decimal(8)))

    assert amounts(plain, "somma_esente") == [Decimal("25.38")]
    assert amounts(night, "base_salary") == amounts(plain, "base_salary")
