"""A domestic employer owes no NASpI contribution on a dismissal.

INPS circ. 25 of 8 February 2013, p. 3: the contribution of L. 92/2012 art.
2 c. 31 "non sia applicabile al rapporto di lavoro domestico, attese le
peculiarità di quest'ultimo".  The household funds the NASpI within the
hourly domestic contributions instead.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.period.inputs import EmploymentPeriod, TerminationCause
from ccnl_engine.inputs import ContributableHours, WeeklyHours
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.termination.naspi.services import NASPI_DISMISSAL


@pytest.mark.parametrize(
    ("ccnl", "level", "hours"),
    [
        ("lavoro-domestico-non-convivente", "B", Decimal(40)),
        ("lavoro-domestico-convivente", "BS", Decimal(54)),
    ],
)
def test_a_household_owes_no_naspi_on_a_dismissal(
    ccnl: str, level: str, hours: Decimal
) -> None:
    """Ten years of service: no item, a final nil decision, no case issue."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(1)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 31),
            ccnl_id=ccnl,
            level_code=level,
            weekly_hours=WeeklyHours(hours),
            full_time_weekly_hours=WeeklyHours(hours),
            contributable_hours=ContributableHours(Decimal(56)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(
                date(2016, 1, 1), date(2026, 3, 10), TerminationCause.DISMISSAL, False
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert not [i for i in result.pay_items if i.item_id.startswith("naspi")]
    (decision,) = (d for d in result.decisions if d.capability == NASPI_DISMISSAL)
    assert (decision.reason_code, decision.amount) == ("not_due", Decimal(0))
    assert decision.inputs == {"employment": "domestic"}
    assert not [i for i in result.issues if i.capability == NASPI_DISMISSAL]
