"""INPS sickness regime of the lavoratori dello spettacolo (circ. 132/2021).

From the fourth day 60% up to the 20th day, 80% from the 21st to the 180th;
no additional contribution: the regime is funded by the ordinary rates.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _inps_share(contributions: int | None) -> Decimal:
    episode = SicknessEpisode(
        "CIN", date(2026, 3, 2), date(2026, 3, 11), daily_contributions=contributions
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="cinema-audiovisivi-industria",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            events=(episode,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_inps_item"),
        Decimal(0),
    )


def test_an_impiegato_is_covered_with_40_contributions() -> None:
    """Impiegati of the FPLS are covered; under 40 contributions INPS pays nothing."""
    assert _inps_share(120) > 0
    assert _inps_share(39) == 0
