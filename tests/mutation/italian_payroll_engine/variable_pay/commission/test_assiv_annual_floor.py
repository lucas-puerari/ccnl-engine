"""Art. 34 annual commission floor does not leak to other workers or CCNLs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    WorkerCategory,
)
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _extra(ccnl: str, roles: frozenset[str], average: str) -> Decimal:
    """Return the gross extra month for the given role and average.

    Returns:
        The December thirteenth gross.
    """
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=roles,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(
            commission=CommissionFacts(
                fixed_part=Decimal(1000), year_average=Decimal(average)
            )
        ),
    )
    return result.period_gross


def test_annual_floor_replaces_the_fixed_part_but_only_for_producers() -> None:
    """EUR 1,528.88 is owed for EUR 1,000 annual commissions, not EUR 2,000."""
    assert _extra(
        "vigilanza-privata-assiv", frozenset({"produttore_esattore"}), "1000"
    ) == Decimal("1528.88")
    assert _extra(
        "vigilanza-privata-assiv", frozenset({"produttore_esattore"}), "1800"
    ) == Decimal(1800)
    with pytest.raises(InvalidInputError, match="year_average"):
        _extra("vigilanza-privata-assiv", frozenset(), "1000")
