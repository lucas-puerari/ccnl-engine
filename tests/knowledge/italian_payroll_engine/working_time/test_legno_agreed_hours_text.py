"""Legno arredamento: part-time hours, flexible weeks and unhealthy work.

CCNL of 2020.  Art. 29 (PDF pp. 32-33): supplementary and elastic hours are paid
"con la quota oraria di retribuzione diretta, maggiorata del 20%", which covers
every indirect and deferred pay.  Art. 19 (pp. 25-26): the hours above the week
that a rest gives back take 14% up to 45 hours a year, 16% up to 80, 18% up to
96 and 20% up to 112, the pay of the month being the same.

Renewal of 2026, art. 73 (pp. 40-41): 10% of minimum and contingenza for the
hours of the unhealthy works it lists and above 40 degrees.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HardshipWorkEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.legno_cases import events_paid, month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_DAY = date(2026, 9, 9)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, "62.26"),
        (OvertimeKind.ELASTIC_INCREASE, "62.26"),
        (OvertimeKind.ELASTIC_PLACEMENT, "10.38"),
    ],
)
def test_part_time_hours(kind: OvertimeKind, amount: str) -> None:
    """Four hours at AS1: 2,257.04 / 174 x 1.20 x 4 = 62.26; moved, x 0.20."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=kind)
    half = {"weekly_hours": WeeklyHours(Decimal(20))}

    result = month("AS1", (2026, 9), event, employment=half)

    assert events_paid(result) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("before", "amount"),
    [(0, "14.95"), (45, "17.09"), (80, "19.23"), (96, "21.36")],
    ids=["14%", "16%", "18%", "20%"],
)
def test_flexible_weeks(before: int, amount: str) -> None:
    """Eight hours at AS2, 2,323.06 / 174 = 13.35092 an hour: the share alone."""
    event = OvertimeEvent(
        _DAY,
        Decimal(8),
        kind=OvertimeKind.MULTIWEEK,
        yearly_overtime_hours_before=Decimal(before),
    )

    assert events_paid(month("AS2", (2026, 9), event)) == [Decimal(amount)]


def test_unhealthy_work() -> None:
    """Twenty hours at AS1: 2,246.71 / 174 x 10% x 20 = 25.82."""
    event = HardshipWorkEvent(_DAY, Decimal(20), ("lavori_nocivi_pericolosi",))

    assert events_paid(month("AS1", (2026, 9), event)) == [Decimal("25.82")]


def test_half_the_week_is_half_the_pay() -> None:
    """CCNL of 2010, art. 29 (p. 73), "principi di proporzionalità".

    20 hours of 40 at AS1 with five steps, each element to the cent: 864.48 +
    258.88 + 5.17 + 22.73 = 1,151.26.
    """
    half, whole = (WeeklyHours(Decimal(h)) for h in (20, 40))
    result = month(
        "AS1",
        (2026, 9),
        hired=date(2015, 1, 1),
        employment={"weekly_hours": half, "full_time_weekly_hours": whole},
    )
    pay = ("base_salary", "allowance_", "seniority")

    assert sum(
        i.amount for i in result.pay_items if i.item_id.startswith(pay)
    ) == Decimal("1151.26")
