"""Overtime on a Sunday of who rests on another day, where every Sunday is festive.

Ten hours on Sunday 8 November 2026, by day and at night, the weekly rest on
Tuesday.  The hour is the monthly pay over the divisor, or that of the CCNL:
- chimica art. 9 points 3, 7 and 8 (PDF p. 49), art. 11 (PDF p. 55): 50%, 70%
  from the 45th hour, at night 50%.  D1: 2,420.26 / 175 = 13.830057: 207.45,
  235.11; eight ordinary hours 50%: 55.32, in the 3x7 cycle 33%: 36.51;
- cooperative agricole art. 58, operai (PDF p. 107): 50%, at night 65%;
  art. 46, impiegati (PDF p. 94): 60%, at night 65%; art. 28 (PDF p. 67).
  Level 4: 1,746.02 / 169 = 10.331479: 154.97, 170.47; 165.30, 170.47;
- operai agricoli art. 43 (PDF pp. 47-48): 40%, at night 45%.
  Area 2: 1,398.09 / 169 = 8.272722: 115.82, 119.95;
- florovivaisti art. 44 (PDF p. 49): 50%, at night 55%.
  Area 2: 8.50259 an hour: 127.54, 131.79;
- forestali, operai, art. 50 (PDF p. 87), art. 11 (PDF p. 39): 50%, at night
  66%.  Third level: 1,471.55 / 169 = 8.707396: 130.61, 144.54;
- ANINSEI art. 38 (PDF pp. 67-68): 50%, at night 65%.
  Level V: 1,589.64 / 165 = 9.634182: 144.51, 158.96;
- Funzioni centrali art. 25 c. 5 (PDF p. 31), art. 29 (PDF p. 35): 30%, at
  night 50%.  Assistenti: 1,987.44 / 156 = 12.74: 165.62, 191.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import Weekday, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_SUNDAY = date(2026, 11, 8)
_CHIMICA = "chimica-farmaceutica-federchimica"
_COOP = "cooperative-consorzi-agricoli"
_AGRI = "operai-agricoli-florovivaisti"


def _paid(
    ccnl: str,
    level: str,
    event: OvertimeEvent | HolidayWorkEvent,
    employment: dict[str, Any] | None = None,
    subsector: str | None = None,
) -> Decimal:
    result: PeriodResult = run(
        "regular",
        11,
        ccnl=ccnl,
        events=(event,),
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": level, "roles": frozenset(), **(employment or {})},
        employer={} if subsector is None else {"subsector": subsector},
    )
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("ccnl", "level", "employment", "subsector", "day", "night"),
    [
        pytest.param(_CHIMICA, "D1", {}, None, "207.45", "207.45", id=_CHIMICA),
        pytest.param(
            _COOP,
            "4",
            {"category": WorkerCategory.OPERAIO},
            None,
            "154.97",
            "170.47",
            id=f"{_COOP}-operaio",
        ),
        pytest.param(
            _COOP,
            "4",
            {"category": WorkerCategory.IMPIEGATO},
            None,
            "165.30",
            "170.47",
            id=f"{_COOP}-impiegato",
        ),
        pytest.param(
            _AGRI, "Area2", {}, "agricoli", "115.82", "119.95", id=f"{_AGRI}-agricoli"
        ),
        pytest.param(
            _AGRI, "Area2", {}, "florovivaisti", "127.54", "131.79", id=f"{_AGRI}-fiori"
        ),
        pytest.param(
            "sistemazioni-idraulico-forestali-operai",
            "O3",
            {},
            None,
            "130.61",
            "144.54",
            id="sistemazioni-idraulico-forestali-operai",
        ),
        pytest.param(
            "scuole-private-laiche-aninsei",
            "V",
            {},
            None,
            "144.51",
            "158.96",
            id="scuole-private-laiche-aninsei",
        ),
        pytest.param(
            "funzioni-centrali-aran",
            "ASSISTENTI",
            {},
            None,
            "165.62",
            "191.10",
            id="funzioni-centrali-aran",
        ),
    ],
)
def test_the_overtime_of_a_sunday(
    ccnl: str,
    level: str,
    employment: dict[str, Any],
    subsector: str | None,
    day: str,
    night: str,
) -> None:
    """The rates of the festive overtime, by day and at night."""
    paid = [
        _paid(
            ccnl,
            level,
            OvertimeEvent(_SUNDAY, Decimal(10), kind=kind),
            employment,
            subsector,
        )
        for kind in (OvertimeKind.SUNDAY, OvertimeKind.NIGHT_SUNDAY)
    ]
    assert paid == [Decimal(day), Decimal(night)]


@pytest.mark.census("cooperative-consorzi-agricoli")
@pytest.mark.parametrize(
    ("kind", "premium"),
    [(HolidayWorkKind.HOLIDAY, "21.54"), (HolidayWorkKind.NIGHT_HOLIDAY, "28.01")],
)
def test_cooperative_holiday_work_includes_seniority(
    kind: HolidayWorkKind, premium: str
) -> None:
    """Four hours at (1746.02 + 3 x 24.79) / 169 give 43.09.

    Art. 46 and 48: add 21.54 (50%) or 28.01 (65%), for 64.63 or 71.10.
    Without seniority the totals were 41.33 + 20.66 or 41.33 + 26.86.
    """
    result = run(
        "regular",
        12,
        ccnl=_COOP,
        hired=date(2019, 1, 1),
        events=(HolidayWorkEvent(date(2026, 12, 8), hours=Decimal(4), kind=kind),),
        employment={"category": WorkerCategory.IMPIEGATO},
    )
    assert {i.item_id: i.amount for i in result.pay_items if "_evt0" in i.item_id} == {
        "2026-12-regular_evt0": Decimal(premium),
        "2026-12-regular_evt0_hours": Decimal("43.09"),
    }


@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_the_sunday_overtime_from_the_45th_hour_of_chimica() -> None:
    """44 hours worked before: 10 x 13.830057 x 1.70 = 235.11."""
    event = OvertimeEvent(
        _SUNDAY,
        Decimal(10),
        kind=OvertimeKind.SUNDAY,
        weekly_hours_before=Decimal(44),
    )
    assert _paid(_CHIMICA, "D1", event) == Decimal("235.11")


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("role", "amount"),
    [
        pytest.param(None, "55.32", id="point-3"),
        pytest.param("turno_3x7", "36.51", id="point-6"),
    ],
)
def test_the_ordinary_sunday_of_chimica(role: str | None, amount: str) -> None:
    """Eight hours: 50% with a rest on another day, 33% in the 3x7 cycle."""
    event = HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY)
    roles = frozenset() if role is None else frozenset({role})
    assert _paid(_CHIMICA, "D1", event, {"roles": roles}) == Decimal(amount)


@pytest.mark.census("sistemazioni-idraulico-forestali-operai")
def test_the_night_overtime_of_a_holiday_of_the_foresters() -> None:
    """Row 9, 66%,: 10 x 8.707396 x 1.66 = 144.54."""
    event = OvertimeEvent(_SUNDAY, Decimal(10), kind=OvertimeKind.NIGHT_HOLIDAY)
    paid = _paid("sistemazioni-idraulico-forestali-operai", "O3", event)
    assert paid == Decimal("144.54")
