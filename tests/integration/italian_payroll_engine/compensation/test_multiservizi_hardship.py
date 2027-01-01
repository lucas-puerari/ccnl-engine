"""Hand oracle: the Multiservizi hardship allowance, 15% of the daily tabellare.

Art. 24 and art. 19, July 2025, level 2 tabellare 779.21: five days a week
15% x 779.21 / 22 = 5.3128, 5.31 a day; six days 15% x 779.21 / 26 =
4.4954, 4.50 a day.  Three qualifying days: 15.93 and 13.50.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_ROLE = frozenset({"lavoro_disagiato"})


@pytest.mark.census("multiservizi-anip")
@pytest.mark.census("multiservizi-cooperative-confapi")
@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [
        ("multiservizi-anip", "15.93"),
        ("multiservizi-cooperative-confapi", "16.77"),
    ],
    ids=["anip", "cooperative"],
)
def test_a_run_pays_the_hardship_days(ccnl_id: str, amount: str) -> None:
    """March 2026, level 2, three days: 779.21 still, or 819.21, 5.59 a day."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code="2",
            opening_state=PeriodState.zero(),
            roles=_ROLE,
            presence_days=3,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    items = {getattr(i, "allowance_code", None): i.amount for i in result.pay_items}
    assert items["HARDSHIP"] == Decimal(amount)
