"""Servizi ambientali, agreement of 9 December 2025, point 1 letter d, p. 95.

"un importo una tantum pari a 100,00 euro lordi sul parametro medio 130,07
[...] in due tranches di pari importo, rispettivamente con la retribuzione del
mese di marzo e del mese di giugno 2026", for January to June 2025.  The table
of Utilitalia circular 2661/L of 26 January 2026 (p. 11) pays 51.65 twice at C1,
88.41 at Q and 33.97 at D2.

By hand, at C1: service from 17 March 2025 is fifteen days of March and four
sixths, 34.43; from 18 March fourteen days and three sixths, 25.83 (25.825);
two months without pay from the employer leave four sixths, 34.43.  A half-time
worker states three of the six months as lost: 25.83.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.igiene_cases import (
    HIRED_2014,
    items,
    payslip,
    worker,
)

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_ZERO = Decimal(0)


@pytest.mark.parametrize("month", [3, 6], ids=["march", "june"])
@pytest.mark.parametrize(
    ("level", "amount"), [("C1", "51.65"), ("Q", "88.41"), ("D2", "33.97")]
)
def test_two_equal_payments(month: int, level: str, amount: str) -> None:
    """P. 95: with the pay of March and of June 2026."""
    assert items(payslip(month, worker(level)))["evt0"] == Decimal(amount)


@pytest.mark.parametrize(
    ("hired", "lost", "amount"),
    [
        (date(2025, 3, 17), _ZERO, "34.43"),
        (date(2025, 3, 18), _ZERO, "25.83"),
        (HIRED_2014, Decimal(2), "34.43"),
        (HIRED_2014, Decimal(3), "25.83"),
    ],
    ids=["fifteen_days", "fourteen_days", "two_unpaid_months", "half_time"],
)
def test_sixths_of_the_covered_months(hired: date, lost: Decimal, amount: str) -> None:
    """P. 95: in proportion to the months of service, a fraction from 15 days."""
    employment = worker(hired=hired, una_tantum_reduced_months=lost)
    assert items(payslip(3, employment))["evt0"] == Decimal(amount)


@pytest.mark.parametrize(
    ("month", "hired"),
    [(5, HIRED_2014), (3, date(2025, 6, 17))],
    ids=["another_month", "hired_in_late_june"],
)
def test_no_payment(month: int, hired: date) -> None:
    """P. 95: no other month pays it, nor fourteen days of June 2025."""
    assert "evt0" not in items(payslip(month, worker(hired=hired)))


def test_it_enters_no_severance() -> None:
    """P. 95: "non è utile ai fini di alcun istituto contrattuale e/o legale".

    The quota loses the 0.50% of the higher pension base, 0.25 on 51.65.
    """
    may, march = items(payslip(5)), items(payslip(3))
    assert may["tfr"] - march["tfr"] <= Decimal("0.26")
    assert march["tfr"] < may["tfr"]
