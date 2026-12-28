"""2013 art. 34, PDF pp. 43-44: subordinate producers' guaranteed minimum.

At level 4 in April 2026 the guaranteed monthly paga is EUR 1,468.88.
With an agreed fixed EUR 1,000 and EUR 100 commissions, the firm adds
EUR 368.88. An annual average of EUR 300 commissions adds EUR 300 to
both whole extra months, above the applicable minimum.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun, PeriodFacts
from ccnl_engine.event.facade import BonusEvent
from ccnl_engine.events import LeaveTakenEvent
from ccnl_engine.inputs import CommissionFacts, EmploymentPeriod, WorkerCategory
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_subordinate_producer_receives_the_monthly_minimum() -> None:
    """Fixed EUR 1,000 plus EUR 100 commission must reach EUR 1,468.88."""
    result = commercio_run(
        BonusEvent(date(2026, 4, 20), Decimal(100), kind="commission"),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(
            commission=CommissionFacts(fixed_part=Decimal(1000)),
        ),
    )
    assert result.period_gross == Decimal("1468.88")


@pytest.mark.parametrize("kind", ["thirteenth", "fourteenth"])
def test_an_extra_month_holds_annual_average_commissions(kind: str) -> None:
    """EUR 300 joins EUR 1,528.88 in December, EUR 1,468.88 in June."""
    run = (
        PayrollRun.thirteenth(2026, 12)
        if kind == "thirteenth"
        else PayrollRun.fourteenth(2026, 6)
    )
    result = commercio_run(
        run=run,
        month=run.month,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(
            commission=CommissionFacts(
                fixed_part=Decimal("1528.88" if kind == "thirteenth" else "1468.88"),
                year_average=Decimal(300),
                twelve_month_average=Decimal(300),
            ),
        ),
    )
    assert result.period_gross == Decimal(
        "1828.88" if kind == "thirteenth" else "1768.88"
    )


def test_five_days_of_ferie_hold_the_annual_average() -> None:
    """EUR 300 / 26 times five days is EUR 57.69 of leave commission."""
    result = commercio_run(
        LeaveTakenEvent(date(2026, 4, 13), LeaveBucket.FERIE, Decimal(5)),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(
            commission=CommissionFacts(
                fixed_part=Decimal("1600.00"),
                twelve_month_average=Decimal(300),
                leave_amount=Decimal("57.69"),
            ),
        ),
    )
    assert result.period_gross == Decimal("1657.69")
