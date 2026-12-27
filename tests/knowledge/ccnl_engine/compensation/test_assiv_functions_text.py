"""2013 art. 31 table B, PDF p. 40: GPG daily function allowances."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun, PeriodFacts
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run
from tests.knowledge.ccnl_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("code", "rate"),
    [("COORDINAMENTO", "3.00"), ("CENTRALE_BC", "4.50"), ("RADIOGENO", "2.00")],
)
def test_a_daily_function_is_paid(code: str, rate: str) -> None:
    """Ten qualifying days pay 10 x the printed daily table B rate, not TFR."""
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({code.lower()}),
        facts=PeriodFacts(presence_days=10),
    )
    assert amounts(result, f"allowance_{code}") == [Decimal(rate) * 10]
    assert result.period_gross == Decimal("1468.88") + Decimal(rate) * 10


def test_a_function_not_worked_pays_nothing() -> None:
    """Art. 31: the function, not the general GPG qualification, earns the rate."""
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset(),
        facts=PeriodFacts(presence_days=10),
    )
    assert all(
        not amounts(result, f"allowance_{code}")
        for code in ("COORDINAMENTO", "CENTRALE_BC", "RADIOGENO")
    )


def test_a_daily_function_is_excluded_from_extra_months_and_tfr() -> None:
    """Art. 31 p. 40: EUR 3 times ten is direct pay only, not TFR or 13th."""
    worker = dict(
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    with_role = commercio_run(
        month=4,
        roles=frozenset({"coordinamento"}),
        facts=PeriodFacts(presence_days=10),
        **worker,
    )
    without = commercio_run(month=4, roles=frozenset(), **worker)
    assert tfr_quota(with_role) == tfr_quota(without)
    extra = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        roles=frozenset({"coordinamento"}),
        facts=PeriodFacts(presence_days=10),
        **worker,
    )
    assert amounts(extra, "allowance_COORDINAMENTO") == []
