"""Area Tessile/Moda, Chimica/Ceramica artigianato, art. 43: ordinary night and holiday.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 77-78):

- Tessile/Moda, every sector: "lavoro notturno 33%; lavoro domenicale e festivo
  diurno 35%; lavoro notturno festivo 50%";
- Chimica, Gomma-Plastica, Vetro: holiday 40%, with a compensatory rest 20%,
  night 30%; Ceramica: night 30%, holiday 35%; "la maggiore assorbe la minore".

Arts. 111 and 115 (pp. 128, 131) pay the hours of a holiday on top of the month;
art. 47 (p. 80) leaves the "sola maggiorazione" when a compensatory rest is taken.

Eight hours, the month over 173: level 3 1,551.03, occhialeria 1,572.09, chimica
and vetro 1,649.46, ceramica D 1,621.73.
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
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")
_HOURS = Decimal(8)


def _paid(subsector: str | None, event: WorkEvent) -> tuple[str, ...]:
    """Pay one event of June 2026.

    Returns:
        The supplement, then the hours when they are paid apart.
    """
    result = run(
        "regular",
        6,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=(event,),
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": WorkerCategory.OPERAIO,
        },
        employer={"subsector": subsector},
    )
    return tuple(str(i.amount) for i in result.pay_items if "_evt0" in i.item_id)


@pytest.mark.parametrize(
    ("subsector", "paid"),
    [
        (None, "23.67"),  # 8.9655 x 8 x 33%
        ("occhialeria", "23.99"),  # 9.0872
        ("chimica", "22.88"),  # 9.5345 x 8 x 30%
        ("ceramica", "22.50"),  # 9.3742 x 8 x 30%
    ],
)
def test_eight_ordinary_night_hours(subsector: str | None, paid: str) -> None:
    """The night supplement alone: the month holds the hours."""
    event = NightShiftEvent(date(2026, 6, 10), hours=_HOURS)
    assert _paid(subsector, event) == (paid,)


@pytest.mark.parametrize(
    ("subsector", "day", "night", "hours"),
    [
        (None, "25.10", "35.86", "71.72"),  # 35% and 50%
        ("occhialeria", "25.44", "36.35", "72.70"),
        ("chimica", "30.51", "30.51", "76.28"),  # 40% absorbs the night 30%
        ("vetro", "30.51", "30.51", "76.28"),
        ("ceramica", "26.25", "26.25", "74.99"),  # 35% absorbs the night 30%
    ],
)
def test_eight_hours_on_a_holiday(
    subsector: str | None, day: str, night: str, hours: str
) -> None:
    """2 June, a Tuesday: the supplement and the hours on top of the month."""
    feast = date(2026, 6, 2)
    found = [
        _paid(subsector, HolidayWorkEvent(feast, hours=_HOURS, kind=kind))
        for kind in (HolidayWorkKind.HOLIDAY, HolidayWorkKind.NIGHT_HOLIDAY)
    ]
    assert found == [(day, hours), (night, hours)]


@pytest.mark.parametrize(
    ("subsector", "kind", "paid"),
    [
        (None, HolidayWorkKind.SUNDAY, "25.10"),
        (None, HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "25.10"),
        ("chimica", HolidayWorkKind.SUNDAY, "15.26"),  # 20%
        ("chimica", HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "15.26"),
        ("ceramica", HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "26.25"),
    ],
)
def test_a_compensatory_rest_leaves_the_supplement_alone(
    subsector: str | None, kind: HolidayWorkKind, paid: str
) -> None:
    """7 June, a Sunday: the rest on another day stands for the hours."""
    event = HolidayWorkEvent(date(2026, 6, 7), hours=_HOURS, kind=kind)
    assert _paid(subsector, event) == (paid,)


@pytest.mark.parametrize(
    ("subsector", "operaio", "impiegato"),
    [
        ("chimica", "76.28", "63.44"),  # 1,649.46 x 8 / 173, and / 26
        ("vetro", "76.28", "63.44"),
        ("ceramica", "74.99", "62.37"),  # 1,621.73
    ],
)
def test_the_liberation_day_on_a_saturday(
    subsector: str, operaio: str, impiegato: str
) -> None:
    """25 April 2026, a declared reading: the chimica and the ceramica have it too.

    Arts. 111 and 115 (pp. 126-128, 131) are of the "Area Tessile/Moda"; art. 49
    (pp. 81-82) says nothing of a Saturday for the others.
    """
    paid = {
        category: run(
            "regular",
            4,
            ccnl="tessile-moda-artigianato-confartigianato",
            employment={
                "level_code": "D" if subsector == "ceramica" else "3",
                "category": category,
                "roles": frozenset(),
            },
            employer={
                "subsector": subsector,
                "contractual_funds": frozenset({"ebna", "sanarti"}),
            },
        ).period_gross
        for category in (WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO)
    }
    month = Decimal("1621.73" if subsector == "ceramica" else "1649.46")
    assert paid == {
        WorkerCategory.OPERAIO: month + Decimal(operaio),
        WorkerCategory.IMPIEGATO: month + Decimal(impiegato),
    }
