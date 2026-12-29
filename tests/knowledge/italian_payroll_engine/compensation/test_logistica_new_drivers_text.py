"""Logistica art. 11 ter, the drivers licensed for less than three years (p. 34).

Read on the page image: "90% della retribuzione tabellare" the first and the
second year, "95%" the third, "100%" from the fourth, for the "neopatentati"
hired "a tempo indeterminato".

At C3 in June 2026 the minimo is 1,971.61, the EPA 50.00 and the EDR 10.04 (a
13-month element): 2,031.65 in all.  The share is of the minimo alone:

- first and second year, 1,971.61 x 0.90 = 1,774.45, the month 1,834.49;
- third year, 1,971.61 x 0.95 = 1,873.03; with the first scatto, 24.79, the
  month is 1,957.86, against 2,056.44 of a driver not new.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _gross(hired: date, *, new: bool) -> Decimal:
    """Return the gross of June 2026 of a C3 driver.

    Returns:
        The gross of the month.
    """
    return commercio_run(
        month=6,
        ccnl_id="logistica-trasporto-confetra-viaggiante",
        level_code="C3",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(entry_pay=new),
        employment_period=EmploymentPeriod(hired, None),
    ).period_gross


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_new_driver_is_paid_a_share_of_the_minimo() -> None:
    """90% for two years, 95% for one; the EPA, the EDR and the scatto whole."""
    assert _gross(date(2026, 1, 1), new=True) == Decimal("1834.49")
    assert _gross(date(2025, 1, 1), new=True) == Decimal("1834.49")
    assert _gross(date(2024, 1, 1), new=True) == Decimal("1957.86")
    assert _gross(date(2024, 1, 1), new=False) == Decimal("2056.44")
