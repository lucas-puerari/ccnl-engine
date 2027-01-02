"""Poste arts. 23, 30, 31 and 33, pp. 64-67, 84-89: hours out of the usual.

Art. 23: the supplementary hours and the elastic clauses pay 15%, the special
elastic clause 8%, "comprensiva dell'incidenza sugli istituti retributivi
indiretti e differiti": the hour holds no 13th and 14th.  Art. 30: the weeks
over the contract hours pay 10%, the hours being rested later; no base is
named, so the hour is that of the overtime, with the 13th and 14th (declared
reading).  Art. 31 V: a call pays "un minimo di 1 ora".  Art. 33: on-call days
15.49 euro, 20.66 on Saturdays, Sundays and holidays.

Level C, September 2026: 1,957.42 / 156 = 12.5476 an hour.  Ten hours x 1.15 =
144.30; x 0.15 = 18.82; x 1.08 = 135.51; x 14/12 x 0.10 = 14.64.  One hour of
overtime: 12.5476 x 14/12 x 1.15 = 16.83.  A part-time of 50%: 978.71.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_DAY = date(2026, 9, 9)


@pytest.mark.parametrize(
    ("kind", "role", "extra"),
    [
        ("supplementare", None, "144.30"),
        ("elastica_collocazione", None, "18.82"),
        ("elastica_aumento", None, "144.30"),
        ("elastica_aumento", "clausola_elastica_speciale", "135.51"),
    ],
    ids=["supplementary", "elastic-moved", "elastic-more", "special-elastic"],
)
def test_ten_hours_of_a_part_time_worker(
    kind: str, role: str | None, extra: str
) -> None:
    """Art. 23 cc. IX-XI, on half the month, 978.71."""
    event = OvertimeEvent(
        _DAY,
        Decimal(10),
        kind=OvertimeKind(kind),
        weekly_hours_before=Decimal(18) if kind == "supplementare" else None,
    )
    result = run(
        "regular",
        9,
        ccnl=_AGREEMENT,
        events=(event,),
        employment={
            "level_code": "C",
            "weekly_hours": WeeklyHours(Decimal(18)),
            "full_time_weekly_hours": WeeklyHours(Decimal(36)),
            "roles": frozenset({role} if role else ()),
        },
    )
    assert amount(result, "_evt0") == Decimal(extra)
    assert result.period_gross == Decimal("978.71") + Decimal(extra)


@pytest.mark.parametrize(
    ("kind", "hours", "paid"),
    [("plurisettimanale", 10, "14.64"), ("weekday", 1, "16.83")],
    ids=["long-week", "call"],
)
def test_hours_of_a_full_time_worker(kind: str, hours: int, paid: str) -> None:
    """Art. 30 III: 10% in a long week; arts. 31 V and 33: a call of an hour."""
    event = OvertimeEvent(_DAY, Decimal(hours), kind=OvertimeKind(kind))
    result = run(
        "regular", 9, ccnl=_AGREEMENT, events=(event,), employment={"level_code": "C"}
    )
    assert amount(result, "_evt0") == Decimal(paid)


@pytest.mark.parametrize(
    ("kind", "day", "quantity", "paid"),
    [
        ("worked_day", _DAY, 2, "30.98"),
        ("rest_day", date(2026, 9, 12), 1, "20.66"),
        ("week", date(2026, 9, 7), 1, "98.11"),
    ],
    ids=["weekdays", "saturday", "week"],
)
def test_the_days_on_call(kind: str, day: date, quantity: int, paid: str) -> None:
    """Art. 33 IV: 2 x 15.49, 20.66, and 5 x 15.49 + 20.66 for six days."""
    event = StandbyEvent(
        event_date=day, kind=StandbyKind(kind), quantity=Decimal(quantity)
    )
    result = run(
        "regular", 9, ccnl=_AGREEMENT, events=(event,), employment={"level_code": "C"}
    )
    assert amount(result, "_evt0") == Decimal(paid)
