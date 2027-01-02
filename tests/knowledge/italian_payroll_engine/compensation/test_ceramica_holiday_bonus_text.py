"""Ceramica industria art. 44, gratifica feriale (CCNL, PDF p. 58).

"Nel corso del mese di luglio sarà corrisposta ai lavoratori una gratifica
feriale nella misura del 12% del totale di minimo contrattuale e IPO."

"Nel caso di inizio o di cessazione del rapporto di lavoro nel corso
dell'anno (dal 1° luglio al 30 giugno)" the worker gets as many twelfths as the
months of service.

July 2026: level C1 (2,133.51 + 123.03) x 12% = 270.78; level F 1,625.62 x
12% = 195.07.  Hired 1 January 2026: six twelfths, 135.39 and 97.54.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("ceramica-industria-confindustria")
@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("C1", date(2025, 1, 1), "270.78"),
        ("F", date(2025, 1, 1), "195.07"),
        ("C1", date(2026, 1, 1), "135.39"),
        ("F", date(2026, 1, 1), "97.54"),
    ],
    ids=["C1-full", "F-full", "C1-half", "F-half"],
)
def test_july_pays_twelve_percent_of_minimo_and_ipo(
    level: str, hired: date, amount: str
) -> None:
    """The bonus year runs from July to June."""
    result = regular_period(
        month=7,
        employment=Employment(
            ccnl_id="ceramica-industria-confindustria",
            level_code=level,
            contract_type=Permanent(),
            seniority=new_hire(2026),
            employment_period=EmploymentPeriod(hired),
        ),
    )

    paid = [i.amount for i in result.pay_items if "holiday_bonus" in i.item_id]
    assert paid == [Decimal(amount)]
