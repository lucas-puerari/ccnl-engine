"""Fiavet signed 2019 p. 60, art. 155, unchanged by the 2024 renewal.

Six triennial steps, beginning the month after maturity, and a level 4
step of EUR 33.05. Service for post-June-1986 hires begins no earlier than
age 18. The rate after a promotion reprices prior increments only at the
next maturity, without back pay.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.inputs import SeniorityPromotion
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _steps(month: int, hired: date, fact: SeniorityFact | None = None) -> Decimal:
    employment = {} if fact is None else {"seniority": fact}
    result = run("regular", month, ccnl=_AGREEMENT, hired=hired, employment=employment)
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("seniority_")),
        Decimal(0),
    )


def test_first_step_starts_next_month_and_no_seventh_step_accrues() -> None:
    """March 7 maturity pays from April 1; long service caps at 6 x 33.05."""
    hired = date(2023, 3, 7)
    assert _steps(3, hired) == 0
    assert _steps(4, hired) == Decimal("33.05")
    assert _steps(3, date(2004, 1, 1)) == Decimal("198.30")


def test_first_step_uses_service_after_age_eighteen() -> None:
    """A March 2022 hire turns 18 in April 2023; first pay is May 2026."""
    hired = date(2022, 3, 7)
    fact = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        birth_date=date(2005, 4, 7),
    )
    assert _steps(4, hired, fact) == 0
    assert _steps(5, hired, fact) == Decimal("33.05")


def test_promotion_reprices_prior_steps_only_at_the_next_maturity() -> None:
    """Before April: EUR 32.54 of level 5; from April: 2 x 33.05 at level 4."""
    hired = date(2020, 3, 7)
    fact = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        promotion=SeniorityPromotion(date(2025, 8, 1), "5"),
    )
    assert _steps(3, hired, fact) == Decimal("32.54")
    assert _steps(4, hired, fact) == Decimal("66.10")
