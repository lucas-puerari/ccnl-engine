"""Signed ABI arts. 69(7-8), 70(1-2, 6-7), 77(9), pp. 182-184, 193.

The employer verifies the qualification, dependency, certification and course
progress before sending the payable amount through the existing BonusEvent.
These are gross cash awards, not inferred from a family member's identity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("qualification", "award"),
    [("secondary school", "133.51"), ("degree", "136.35"), ("masters", "85.22")],
)
def test_an_eligible_worker_receives_the_one_time_degree_award(
    qualification: str, award: str
) -> None:
    """Art. 69(7-8): e.g. 2,742.34 + 136.35 = EUR 2,878.69."""
    assert qualification
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 6),
        BonusEvent(date(2026, 6, 15), Decimal(award)),
    )
    assert result.period_gross == Decimal("2742.34") + Decimal(award)


@pytest.mark.parametrize(
    ("student", "award"),
    [
        ("lower secondary", "74.89"),
        ("upper secondary", "105.87"),
        ("university", "216.91"),
        ("upper secondary away", "157.52"),
        ("university away", "294.38"),
    ],
)
def test_the_certified_dependent_student_award(student: str, award: str) -> None:
    """Art. 70(1-2): away increments are 51.65 and 77.47 EUR."""
    assert student
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 10),
        BonusEvent(date(2026, 10, 15), Decimal(award)),
    )
    assert result.period_gross - Decimal("2742.34") == Decimal(award)


def test_first_year_university_advance_is_credited_against_final_award() -> None:
    """Art. 70(6-7): 116.20 in December; 216.91 - 116.20 = 100.71 in March.

    Course progress and the 40-credit condition are employer-verified inputs.
    """
    december = _run(
        "3A1",
        PayrollRun.regular(2026, 12),
        BonusEvent(date(2026, 12, 15), Decimal("116.20")),
    )
    march = _run(
        "3A1",
        PayrollRun.regular(2027, 3),
        BonusEvent(date(2027, 3, 15), Decimal("100.71")),
    )
    assert december.period_gross - Decimal("2742.34") == Decimal("116.20")
    assert march.period_gross - Decimal("2742.34") == Decimal("100.71")


def test_certified_dependent_child_disability_annual_provision() -> None:
    """Art. 77(9): age below 26 and certification yield EUR 103.29 a year."""
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 6),
        BonusEvent(date(2026, 6, 15), Decimal("103.29")),
    )
    assert result.period_gross == Decimal("2845.63")
