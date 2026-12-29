"""Turismo Confesercenti: the agenzie staff in service on 30 April 1990.

CNEL 246905 art. 408 (p. 264): eight increments, those matured before
1 July 1993 re-proportioned by art. 317 of the CCNL of 22 July 2003.
Maintainer decision of 2026-12-06: the caller states the matured amount in
``SeniorityFact.earned``; later increments add at the art. 407 amount
(level 4 33.05 EUR) up to eight.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period


def _seniority(fact: SeniorityFact, month: int) -> Decimal:
    """Return the level 4 increments of ``month`` 2026 of a 1990 hire.

    Returns:
        The sum of the seniority pay items.
    """
    result = regular_period(
        month=month,
        employment=Employment(
            ccnl_id="turismo-confesercenti",
            level_code="4",
            seniority=fact,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(1990, 1, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(5), subsector="agenzie_viaggio"),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "seniority_earning"),
        Decimal(0),
    )


def _fact(months: int, as_of: date, earned: EarnedIncrements | None) -> SeniorityFact:
    return SeniorityFact(months, as_of, SenioritySource.PAYSLIP, earned=earned)


@pytest.mark.parametrize(
    ("earned", "amount"),
    [(EarnedIncrements(8, Decimal("241.17")), "241.17"), (None, "264.40")],
    ids=["stated", "art-407"],
)
def test_the_stated_amount_replaces_the_art_407_pricing(
    earned: EarnedIncrements | None, amount: str
) -> None:
    """Eight matured: the stated 241.17, else 8 x 33.05."""
    assert _seniority(_fact(437, date(2026, 6, 1), earned), 6) == Decimal(amount)


@pytest.mark.parametrize(
    ("months", "count", "monthly", "month", "amount"),
    [
        (250, 6, "180.00", 2, "180.00"),
        (250, 6, "180.00", 3, "213.05"),
        (286, 7, "210.00", 2, "210.00"),
        (286, 7, "210.00", 3, "243.05"),
        (322, 8, "240.00", 3, "240.00"),
    ],
    ids=["six", "seventh", "seven", "eighth", "no-ninth"],
)
def test_later_increments_add_at_the_art_407_amount_up_to_eight(
    months: int, count: int, monthly: str, month: int, amount: str
) -> None:
    """252 and 288 months mature the seventh and eighth at 33.05; no ninth."""
    fact = _fact(months, date(2026, 1, 1), EarnedIncrements(count, Decimal(monthly)))
    assert _seniority(fact, month) == Decimal(amount)
