"""Federmeccanica 22 November 2025, the permits of a month served in part.

Tit. III art. 5 (PDF p. 113): "in ragione di anno di servizio ed in misura
proporzionalmente ridotta per le frazioni di esso, 13 permessi annui
retribuiti di 8 ore (pari a complessive 104 ore)".  No rule on the month, so
the month accrues the calendar days served over its own days.  Leaves with no
seniority "per nessun istituto" (Tit. VI art. 11, p. 182) take theirs off.

June 2026 has 30 days, a full month is 104 / 12 = 8.67 hours:

- hired on the 16th, 15 days: half, 4.33 hours, 52 of the 104 a year;
- hired on the 18th, 13 days: 104 x 13 / 30 = 45.07 a year, 3.76 hours;
- a leave without seniority from the 1st to the 12th: 18 days, 62.40 a year.

C3, 2,211.43 over 173 = 12.7828 an hour: 4.3333 hours are 55.39.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")


def _yearly(*events: AbsenceEvent, **dates: date) -> Decimal:
    """Return the permits of June 2026 in hours of a year.

    Returns:
        Twelve times the hours accrued.
    """
    result = run(
        6,
        *events,
        subsector="general",
        qualifying_shifts=False,
        hired=dates.get("hired", date(2024, 1, 1)),
        ended=dates.get("ended"),
    )
    balances = result.closing_state.accrual.leave.balances
    (permits,) = (b for b in balances if b.bucket is LeaveBucket.ROL)
    assert permits.exact
    return permits.accrued_twelfths.quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    ("dates", "hours"),
    [
        ({}, "104.00"),
        ({"hired": date(2026, 6, 16)}, "52.00"),
        ({"hired": date(2026, 6, 18)}, "45.07"),
        ({"ended": date(2026, 6, 15)}, "52.00"),
    ],
    ids=["whole", "hired-16-june", "hired-18-june", "ended-15-june"],
)
def test_the_month_served_in_part(dates: dict[str, date], hours: str) -> None:
    """The days served over the thirty of June."""
    assert _yearly(**dates) == Decimal(hours)


def test_a_leave_out_of_the_seniority_takes_its_days_off() -> None:
    """Twelve days of unpaid leave: 18 of 30."""
    leave = AbsenceEvent(
        date(2026, 6, 1),
        Decimal(72),
        hourly_rate=Decimal("12.78"),
        end_date=date(2026, 6, 12),
        suspends_accrual=True,
    )

    assert _yearly(leave) == Decimal("62.40")


def test_the_end_pays_the_hours_of_the_days_served() -> None:
    """Dismissed on 15 June: 4.3333 hours at 12.7828, one scatto apart."""
    result = run(6, hired=date(2025, 1, 1), ended=date(2026, 6, 15))
    items = {i.item_id: i.amount for i in result.pay_items}

    assert items["leave_rol_2026-06-regular"] == Decimal("55.39")
