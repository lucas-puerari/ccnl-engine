"""The waiting days of the hourly treatment go by the length of the illness."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.types import present


@pytest.mark.parametrize(
    ("length", "coefficient"),
    [(6, "0"), (7, "0.5495"), (12, "0.5495"), (13, "1.0495")],
)
def test_the_longest_tier_passed_pays_the_waiting_days(
    length: int, coefficient: str
) -> None:
    """Edilizia ANCE art. 26: more than 6 days, then more than 12."""
    work = present(load_ccnl("edilizia-ance").work_rules)
    hourly = present(present(work.sickness_rules).hourly_employer_integration)

    assert hourly.waiting_days == 3
    for index in (1, 3):
        assert hourly.coefficient(index, length, Decimal("0.5")) == Decimal(coefficient)


def test_the_day_after_the_waiting_days_goes_by_the_day_bands() -> None:
    """The same for a short and a long illness: the length is not asked."""
    work = present(load_ccnl("edilizia-ance").work_rules)
    hourly = present(present(work.sickness_rules).hourly_employer_integration)

    short, long = (hourly.coefficient(4, n, Decimal("0.5")) for n in (6, 13))

    assert short == long == Decimal("0.3795")
