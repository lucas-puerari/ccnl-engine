"""Logistica, cooperative section art. 63 B, the injury of a member (p. 101).

Read on the page image: the employer advances the INAIL indemnity and reaches,
"compresa la carenza", 100% of the pay of points 1, 2, 3, 4 and 6 of art. 61
on the first day after the injury, 90% from the second to the fourth, 100%
from the fifth.

Injured on Monday 9 March 2026, back on the 21st; a day is 1/22 of the month:

- level 3, minimum 1,916.84 / 22 = 87.13: waiting days 87.13 x (1 + 0.90 +
  0.90) = 243.96; INAIL 1,946.84 / 168 x 39 / 6 x 60% = 45.19 for the eight
  days from the 13th to the 20th = 361.56; Friday the 13th, the fourth day, at
  90% and the five working days after it whole, 87.13 x 5.9 = 514.07, less
  361.56 = 152.51;
- level C3, 1,971.61 / 22 = 89.62: 250.94; INAIL on 2,021.61, 375.44; 89.62 x
  5.9 = 528.74, less 375.44 = 153.30.

The cents follow the days deducted, each rounded by element.
An employee who is no member has art. 63 B whole, on the whole monthly pay:
265.48, 361.56 and 169.39 at level 3.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

_INJURY = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 20))


def _paid(ccnl_id: str, level: str, subsector: str | None) -> tuple[Decimal, ...]:
    """Run March 2026 for an operaio injured on the 9th.

    Returns:
        The waiting days, the INAIL indemnity advanced and the top-up.
    """
    result = commercio_run(
        _INJURY,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        employer=EmployerProfile(
            headcount=Headcount(20),
            legacy_section_applicable=False,
            subsector=subsector,
        ),
    )
    items = {i.item_id.rsplit("_", 1)[1]: i.amount for i in result.pay_items}
    return items["crnz"], items["inail"], items["intg"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_injury_of_an_operaio() -> None:
    """Level 3, a member and an employee who is none."""
    ccnl = "logistica-trasporto-confetra"
    assert _paid(ccnl, "3", "cooperazione_soci") == (
        Decimal("243.96"),
        Decimal("361.56"),
        Decimal("152.51"),
    )
    assert _paid(ccnl, "3", None) == (
        Decimal("265.48"),
        Decimal("361.56"),
        Decimal("169.39"),
    )


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_injury_of_a_driver() -> None:
    """Level C3, a member."""
    ccnl = "logistica-trasporto-confetra-viaggiante"
    assert _paid(ccnl, "C3", "cooperazione_soci") == (
        Decimal("250.94"),
        Decimal("375.44"),
        Decimal("153.30"),
    )
