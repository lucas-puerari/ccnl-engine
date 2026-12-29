"""Portieri Confedilizia, art. 144: the fine and the suspension.

Agreement of 30 October 2025, PDF p. 84: "La multa non può eccedere l'ammontare
di 4 ore di salario".  The salario is the conglobato alone (arts. 114 and 120): an
A3 has 1,359.32 / 195 = 6.970872 an hour, four 27.88; a B4 1,342.34 / 173 =
7.759191, four 31.04.  C. 1 d): "sospensione dal servizio e dalla retribuzione fino
a 5 giorni": 1,379.32 / 26 a day for an A3 with two scatti.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")


@pytest.mark.parametrize(
    ("level", "fine", "withheld"),
    [("A3", "100", "27.88"), ("A3", "20", "20"), ("B4", "100", "31.04")],
    ids=["above", "below", "by-the-hour"],
)
def test_the_fine_stops_at_four_hours_of_salary(
    level: str, fine: str, withheld: str
) -> None:
    """Out of the net pay; the gross and the TFR stay."""
    event = DisciplinaryFineEvent(date(2026, 4, 10), Decimal(fine))
    plain, fined = month(level, 4), month(level, 4, event)

    assert item(fined, "disciplinary_fine") == Decimal(withheld)
    assert fined.period_gross == plain.period_gross
    assert fined.period_net == plain.period_net - Decimal(withheld)
    assert item(fined, "tfr_") == item(plain, "tfr_")


def test_a_suspension_of_five_days() -> None:
    """1,379.32 / 26 x 5 = 265.25; five days are the most, which nothing checks."""
    off = AbsenceEvent(
        date(2026, 4, 13),
        Decimal("37.5"),
        end_date=date(2026, 4, 17),
        working_days=5,
        suspends_accrual=False,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )
    result = month("A3", 4, off)

    (taken,) = (i.amount for i in result.pay_items if i.kind == "absence_deduction")
    assert taken == Decimal("265.25")
