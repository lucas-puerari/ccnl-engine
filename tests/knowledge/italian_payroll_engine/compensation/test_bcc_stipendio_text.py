"""Banche di Credito Cooperativo: the stipendio, its months, a holiday on rest.

Testo coordinato of the CCNL of 9 July 2024 (First CISL copy).  Allegato A (PDF
p. 144): the monthly stipendio from 1 January 2026 (the tax years of the
earlier tranches are not in the bundle).  Art. 45 (p. 65): 13 monthly payments.
Art. 126 (p. 136): a holiday on the weekly rest is paid "una somma equivalente
alla retribuzione giornaliera", which art. 114 (pp. 126-127) takes as 90.66% of
a twelfth of the yearly pay over the weekly days x 52 / 12, rounded down to a
half: 21.5 on five days, 26 on six.

Level 3AP1: 2,742.34 x 13 / 12 x 0.9066 / 21.5 = 125.27 and / 26 = 103.59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("bcc-credito-cooperativo")

_ID = "bcc-credito-cooperativo"
_HIRED = EmploymentPeriod(date(2025, 1, 1))


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("QD4", "5160.06"),
        ("QD3", "4396.88"),
        ("QD2", "3965.48"),
        ("QD1", "3743.21"),
        ("3AP4", "3341.90"),
        ("3AP3", "3059.49"),
        ("3AP2", "2890.41"),
        ("3AP1", "2742.34"),
        ("2AP2", "2572.11"),
        ("2AP1", "2406.80"),
        ("1AP", "2241.53"),
    ],
)
def test_the_stipendio_of_2026(level: str, amount: str) -> None:
    """Allegato A, table 1."""
    result = commercio_run(ccnl_id=_ID, level_code=level, employment_period=_HIRED)

    assert amounts(result, "base_salary") == [Decimal(amount)]


def test_the_only_further_month_is_the_thirteenth() -> None:
    """A whole stipendio in December."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=_ID,
        level_code="3AP1",
        employment_period=_HIRED,
    )

    assert amounts(result, "base_salary") == [Decimal("2742.34")]


@pytest.mark.parametrize(
    ("week", "quota"),
    [(5, "125.27"), (6, "103.59")],
    ids=["five-days", "six-days"],
)
def test_ognissanti_on_the_weekly_rest(week: int, quota: str) -> None:
    """1 November 2026 is a Sunday: one daily pay of art. 114."""
    result = commercio_run(
        month=11,
        ccnl_id=_ID,
        level_code="3AP1",
        employment_period=_HIRED,
        full_time_week_days=week,
    )

    assert amounts(result, "sunday_holiday") == [Decimal(quota)]
