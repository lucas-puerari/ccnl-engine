"""Cinema audiovisivi: the overtime rates of each sector agreement.

Signed text of 23 July 2025, PDF pp. 51-54.  Level 4 in August 2026 is
1,800.32 a month, an hour (art. 25, over 173) 10.4064.  Four hours of overtime
on one day, in hours of pay:

- distribuzione and produzione: 4 x 1.35 = 5.40 (56.19), at night 4 x 1.60 =
  6.40 (66.60), festive 4 x 1.70 = 6.80 (70.76), festive at night 4 x 1.80 =
  7.20 (74.93), the sixth day as a working day;
- doppiaggio: 2 x 1.30 + 2 x 1.40 = 5.40, at night 2 x 1.50 + 2 x 1.85 = 6.70
  (69.72), festive 7.40 (77.01), festive at night 8.00 (83.25), sixth day 4 x
  1.30 = 5.20 (54.11);
- sviluppo e stampa: 1.25 + 1.35 + 2 x 1.40 = 5.40, at night 1.60 + 3 x 1.80
  = 7.00 (72.85), festive 7.20 by day and at night, sixth day 5.00 (52.03);
- teatri di posa: 2 x 1.30 + 1.40 + 1.60 = 5.60 (58.28), by day and at night;
  for the impiegati 2 x 1.35 + 1.40 + 1.60 = 5.70 (59.32) by day; festive 2 x
  1.80 + 1.90 + 2.00 = 7.50 (78.05); sixth day 5.20, 5.40 for the impiegati.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("cinema-audiovisivi-industria")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_DAY, _SIXTH, _NIGHT = OvertimeKind.WEEKDAY, OvertimeKind.SATURDAY, OvertimeKind.NIGHT
_FESTIVE, _SUNDAY = OvertimeKind.HOLIDAY, OvertimeKind.SUNDAY
_FESTIVE_NIGHT, _SUNDAY_NIGHT = OvertimeKind.NIGHT_HOLIDAY, OvertimeKind.NIGHT_SUNDAY


def _run(
    sector: str | None, kind: OvertimeKind, category: WorkerCategory | None = _O
) -> PeriodResult:
    return run(
        "regular",
        8,
        ccnl="cinema-audiovisivi-industria",
        events=(OvertimeEvent(date(2026, 8, 11), Decimal(4), kind=kind),),
        employment={"category": category},
        employer={"subsector": sector},
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "evt" in i.item_id), Decimal(0))


@pytest.mark.parametrize("sector", ["distribuzione", "produzione"])
def test_distribution_and_production(sector: str) -> None:
    """35%, 60%, 70% and 80%, the same table in the two agreements."""
    paid = [_paid(_run(sector, k)) for k in (_DAY, _NIGHT, _FESTIVE, _FESTIVE_NIGHT)]
    assert paid == [Decimal(a) for a in ("56.19", "66.60", "70.76", "74.93")]


def test_dubbing() -> None:
    """30% then 40%, at night 50% then 85%, festive 85% and 100%."""
    kinds = (_DAY, _NIGHT, _FESTIVE, _FESTIVE_NIGHT)
    paid = [_paid(_run("doppiaggio", k)) for k in kinds]
    assert paid == [Decimal(a) for a in ("56.19", "69.72", "77.01", "83.25")]


def test_development_and_printing() -> None:
    """25%, 35%, then 40%; at night 60% then 80%; festive 80% at any hour."""
    kinds = (_DAY, _NIGHT, _FESTIVE, _FESTIVE_NIGHT)
    paid = [_paid(_run("sviluppo_stampa", k)) for k in kinds]
    assert paid == [Decimal(a) for a in ("56.19", "72.85", "74.93", "74.93")]


@pytest.mark.parametrize(
    ("category", "day"), [(_O, "58.28"), (_I, "59.32")], ids=["operaio", "impiegato"]
)
def test_studios(category: WorkerCategory, day: str) -> None:
    """30% (35% for the impiegati by day), 40%, 60%; festive 80%, 90%, 100%."""
    kinds = (_DAY, _NIGHT, _FESTIVE, _FESTIVE_NIGHT)
    paid = [_paid(_run("teatri_di_posa", k, category)) for k in kinds]
    assert paid == [Decimal(a) for a in (day, "58.28", "78.05", "78.05")]


@pytest.mark.parametrize(
    ("sector", "category", "amount"),
    [
        ("distribuzione", _O, "56.19"),
        ("doppiaggio", _O, "54.11"),
        ("sviluppo_stampa", _O, "52.03"),
        ("teatri_di_posa", _O, "54.11"),
        ("teatri_di_posa", _I, "56.19"),
    ],
    ids=["distribution", "dubbing", "development", "studios", "studios-impiegato"],
)
def test_the_sixth_day(sector: str, category: WorkerCategory, amount: str) -> None:
    """One rate for all the hours: 35%, 30%, 25%, 30%, 35%."""
    assert _paid(_run(sector, _SIXTH, category)) == Decimal(amount)


@pytest.mark.parametrize(
    "sector",
    ["distribuzione", "produzione", "doppiaggio", "sviluppo_stampa", "teatri_di_posa"],
)
def test_a_sunday_is_festive(sector: str) -> None:
    """Art. 18: "quello compiuto di domenica o nelle altre giornate festive"."""
    assert _paid(_run(sector, _SUNDAY)) == _paid(_run(sector, _FESTIVE))
    night = _paid(_run(sector, _SUNDAY_NIGHT))
    assert night == _paid(_run(sector, _FESTIVE_NIGHT))


def test_a_run_without_the_sector_is_told() -> None:
    """The first sector of the text prices it, with a notice."""
    result = _run(None, _DAY)
    assert "subsector_unknown" in {i.code for i in result.issues}
    assert _paid(result) == Decimal("56.19")
