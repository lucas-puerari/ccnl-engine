"""Noleggio autobus ANAV, agreement of 23 May 2025, "Una Tantum" (PDF p. 1).

600 euro at C2 "da riparametrare secondo la vigente scala parametrale" (C2
134, A1 200), in two equal instalments, June 2025 and January 2026.  Second
instalment: C2 600 / 2 = 300.00, A1 600 x 200/134 / 2 = 447.76.  Hired on 16
March 2024, 15 of the 17 months count: 300.00 x 15/17 = 264.71.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("noleggio-autobus-conducente-anav")
@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("C2", date(2023, 1, 1), "300.00"),
        ("A1", date(2023, 1, 1), "447.76"),
        ("C2", date(2024, 3, 16), "264.71"),
        ("C2", date(2025, 6, 1), "0.00"),
    ],
    ids=["c2", "a1", "fifteen-of-seventeen", "hired-after-the-signing"],
)
def test_the_instalment_of_january_2026(level: str, hired: date, amount: str) -> None:
    """It is paid with January's pay to the staff in force on 23 May 2025."""
    result = regular_period(
        month=1,
        employment=Employment(
            ccnl_id="noleggio-autobus-conducente-anav",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            una_tantum_reduced_months=Decimal(0),
        ),
    )

    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert sum(paid, Decimal(0)) == Decimal(amount)
