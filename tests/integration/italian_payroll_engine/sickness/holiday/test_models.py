"""A national holiday falling in a sickness: the CCNL target of the day.

Studi professionali art. 124: the employer tops the INPS indemnity of a
festività in a sickness up to 100% of the pay.  A Studi impiegato of
level 3 sick from Monday 27 April to Friday 8 May 2026 is paid in May at
75% on days 4-20 (art. 117); Friday 1 May reaches 100%: the integration
of May rises by 25% of the daily quota, 459.41 / 7 = 65.63, by 16.41, from
114.85 to 131.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire


def _may(slug: str, level: str) -> dict[str, Decimal]:
    episode = sickness_episode("2026-04-27", date(2026, 4, 27), date(2026, 5, 8))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 5),
            payment_date=date(2026, 5, 27),
            ccnl_id=slug,
            level_code=level,
            seniority=new_hire(),
            opening_state=PeriodState.zero(),
            events=(episode,),
            category=WorkerCategory.IMPIEGATO,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.census("studi-professionali-confprofessioni")
def test_the_holiday_of_studi_reaches_one_hundred_percent() -> None:
    """1 May at 100% instead of 75%: 114.85 + 16.41."""
    assert _may("studi-professionali-confprofessioni", "3") == {
        "abs": Decimal("459.41"),
        "inps": Decimal("229.71"),
        "intg": Decimal("131.26"),
    }
