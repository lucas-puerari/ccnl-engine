"""2013 art. 108, PDF p. 75: administrative presence is EUR 0.63 per day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_administrative_presence_for_ten_days() -> None:
    """Ten actual days at 0.63 give EUR 6.30 in addition to the monthly wage."""
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"presenza_amministrativa"}),
        facts=PeriodFacts(presence_days=10),
    )
    assert amounts(result, "allowance_PRESENZA_AMMINISTRATIVA") == [Decimal("6.30")]
    assert result.period_gross == Decimal("1475.18")


def test_no_administrative_presence_without_qualifying_days() -> None:
    """A role without days worked earns no presence allowance."""
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"presenza_amministrativa"}),
        facts=PeriodFacts(presence_days=0),
    )
    assert amounts(result, "allowance_PRESENZA_AMMINISTRATIVA") == []


def test_administrative_presence_not_added_to_thirteenth() -> None:
    """Art. 108 p. 75 reserves the 13th inclusion for GPG night and risk rates."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"presenza_amministrativa"}),
        facts=PeriodFacts(presence_days=10),
    )
    assert amounts(result, "allowance_PRESENZA_AMMINISTRATIVA") == []
    assert result.period_gross == Decimal("1528.88")
