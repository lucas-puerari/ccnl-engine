"""2013 art. 34, PDF pp. 43-44: subordinate producers' monthly floor.

At level 4 in April 2026 the guaranteed monthly paga is EUR 1,468.88.
With an agreed fixed EUR 1,000 and EUR 100 commissions, the firm adds
EUR 368.88. The distinct extra-month and ferie rule is still open.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PeriodFacts
from ccnl_engine.event.facade import BonusEvent
from ccnl_engine.inputs import CommissionFacts, EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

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
        facts=PeriodFacts(commission=CommissionFacts(fixed_part=Decimal(1000))),
    )
    assert result.period_gross == Decimal("1468.88")
    assert amounts(result, "allowance_commission_guarantee") == [Decimal("368.88")]
