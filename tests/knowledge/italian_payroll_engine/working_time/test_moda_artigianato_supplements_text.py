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

from italian_payroll_engine.errors import InvalidInputError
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
    ("on_shifts", "paid"),
    [(False, "26.25"), (True, "7.50")],  # 9.3742 x 8 x 35%, 10%
)
def test_a_ceramic_sunday_depends_on_the_shifts(on_shifts: bool, paid: str) -> None:
    """Art. 43 (p. 78), points 6 and 7: 35%, 10% "per gli addetti a turni avvicendati".

    Art. 49 (p. 82) counts "le domeniche" among the festività, so the Sunday of a
    worker who is not on shifts is the "lavoro festivo" at 35%.
    """
    event = HolidayWorkEvent(
        date(2026, 6, 7),
        hours=_HOURS,
        kind=HolidayWorkKind.SUNDAY,
        in_periodic_shift=on_shifts,
    )
    assert _paid("ceramica", event) == (paid,)


def test_a_ceramic_sunday_asks_whether_the_worker_is_on_shifts() -> None:
    """Neither rate is taken by itself when the shifts are not stated."""
    event = HolidayWorkEvent(
        date(2026, 6, 7), hours=_HOURS, kind=HolidayWorkKind.SUNDAY
    )
    with pytest.raises(InvalidInputError, match="turnista is not stated"):
        _paid("ceramica", event)


def _gross(subsector: str | None, category: WorkerCategory, month: int) -> Decimal:
    return run(
        "regular",
        month,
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


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("subsector", "month"),
    [
        ("chimica", "1649.46"),
        ("vetro", "1649.46"),
        ("concia", "1649.46"),
        ("ceramica", "1621.73"),
    ],
)
def test_the_liberation_day_on_a_saturday(
    subsector: str, month: str, category: WorkerCategory
) -> None:
    """25 April 2026: the month alone outside the Area Tessile/Moda.

    Arts. 111 and 115 (pp. 126-128, 131) stand under the headings of the "Area
    Tessile/Moda"; art. 49 (pp. 81-82) says nothing of a Saturday for the others.
    """
    assert _gross(subsector, category, 4) == Decimal(month)


@pytest.mark.parametrize(
    ("category", "day"),
    [
        (WorkerCategory.OPERAIO, "71.72"),  # 1,551.03 x 8 / 173
        (WorkerCategory.IMPIEGATO, "59.66"),  # 1,551.03 / 26
    ],
)
def test_the_textile_area_keeps_the_saturday(
    category: WorkerCategory, day: str
) -> None:
    """25 April 2026, arts. 111 and 115: "con la domenica o con il sabato"."""
    assert _gross(None, category, 4) == Decimal("1551.03") + Decimal(day)


@pytest.mark.parametrize(
    ("subsector", "month", "days"),
    [
        ("chimica", "1716.46", "158.75"),  # 1,716.46 x 16 / 173
        ("ceramica", "1680.80", "155.45"),  # 1,680.80 x 16 / 173
    ],
)
def test_a_sunday_holiday_is_still_paid_in_every_sector(
    subsector: str, month: str, days: str
) -> None:
    """November 2026: All Saints on a Sunday, 4 November on the same one.

    Art. 49 (p. 83) pays 4 November "come festività coincidente con la domenica".
    """
    paid = _gross(subsector, WorkerCategory.OPERAIO, 11)
    assert paid == Decimal(month) + Decimal(days)
