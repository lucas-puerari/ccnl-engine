"""Direct employer integration of hourly building workers under Art. 26.

March 2026 level 1: minimum 1117.36 + ex contingenza 512.87 =
1630.23 per 173 hours, excluding EDR 10.33. Each payable day takes
40/6 hours; Sundays and holidays do not receive the employer coefficient.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode


@pytest.mark.census("edilizia-ance")
@pytest.mark.parametrize(
    ("days", "waiting", "integration"),
    [
        (3, Decimal(0), Decimal(0)),
        (10, Decimal("103.56"), Decimal("143.05")),
        (30, Decimal("197.79"), Decimal("436.26")),
    ],
)
def test_hourly_employer_sickness_episode(
    days: int, waiting: Decimal, integration: Decimal
) -> None:
    """Three days: zero; ten: 3*.5495 = 103.56 and 6*.3795 = 143.05.

    Thirty: 3*1.0495 = 197.79; 15*.3795 plus 8*.1565 = 436.26.
    All multipliers use (1630.23 / 173) * (40 / 6); each day band is
    rounded to cents separately. No sick hours deduct from hourly wages.
    """
    episode = sickness_episode(
        "march-illness", date(2026, 3, 2), date(2026, 3, days + 1)
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="edilizia-ance",
        level_code="1",
        seniority=new_hire(),
        opening_state=PeriodState.zero(),
        events=(episode,),
        category=WorkerCategory.OPERAIO,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    amounts = {
        item.item_id.rsplit("_", 1)[1]: item.amount
        for item in result.pay_items
        if "_evt" in item.item_id
    }
    assert amounts.get("crnz", Decimal(0)) == waiting
    assert amounts.get("intg", Decimal(0)) == integration
    assert "abs" not in amounts
    assert ("missing_fact", "weekly_hours") not in {
        (blocker.code, blocker.detail) for blocker in result.blockers
    }


def _march_request(episode: SicknessEpisode) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="edilizia-ance",
        level_code="1",
        seniority=new_hire(),
        opening_state=PeriodState.zero(),
        events=(episode,),
        category=WorkerCategory.OPERAIO,
    )


def _employer_items(request: PeriodCalculationRequest) -> tuple[Decimal, Decimal]:
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    return (
        sum(
            (i.amount for i in result.pay_items if i.item_id.endswith("_crnz")),
            Decimal(0),
        ),
        sum(
            (i.amount for i in result.pay_items if i.item_id.endswith("_intg")),
            Decimal(0),
        ),
    )


def test_twenty_hour_week_uses_agreed_hours_divided_by_six() -> None:
    """Seven days: (1630.23/173)*(20/6)*(3*.5495+3*.3795) = EUR 87.54."""
    episode = sickness_episode("part-time", date(2026, 3, 2), date(2026, 3, 8))
    request = replace(
        _march_request(episode),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    assert _employer_items(request) == (Decimal("51.78"), Decimal("35.76"))


def test_recognised_relapse_continues_the_inps_day_coefficient() -> None:
    """After 10 days, March 16-20 are days 11-15: 5*.3795*62.821965 = 119.20."""
    prior = sickness_episode("original", date(2026, 3, 2), date(2026, 3, 11))
    relapse = sickness_episode(
        "recognised", date(2026, 3, 16), date(2026, 3, 20), "original"
    )
    request = replace(_march_request(prior), events=(prior, relapse))
    assert _employer_items(request) == (Decimal("103.56"), Decimal("262.25"))


def test_termination_inside_episode_stops_employer_cash() -> None:
    """March 2-6 only: 3*.5495*62.821965 = 103.56; 2*.3795 = 47.68."""
    episode = sickness_episode("ill", date(2026, 3, 2), date(2026, 3, 11))
    request = replace(
        _march_request(episode),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 3, 6), TerminationCause.RESIGNATION
        ),
    )
    assert _employer_items(request) == (Decimal("103.56"), Decimal("47.68"))


@pytest.mark.parametrize(
    ("hours", "waiting", "integration"),
    [
        (None, Decimal("103.56"), Decimal("143.05")),
        (Decimal(0), Decimal("103.56"), Decimal("143.05")),
        (Decimal(8), Decimal("98.77"), Decimal("136.43")),
        (Decimal(173), Decimal(0), Decimal(0)),
        (Decimal(200), Decimal(0), Decimal(0)),
    ],
)
def test_unjustified_absence_of_the_month_before_reduces_the_treatment(
    hours: Decimal | None, waiting: Decimal, integration: Decimal
) -> None:
    """Art. 26: 1/173 less for each hour of unjustified absence the month before.

    Ten days from 2 March: 103.56 and 143.05 with none; eight hours leave
    165/173 of each, 98.77 and 136.43; 173 hours or more leave nothing.
    """
    episode = replace(
        sickness_episode("absent", date(2026, 3, 2), date(2026, 3, 11)),
        unjustified_absence_hours_before=hours,
    )
    assert _employer_items(_march_request(episode)) == (waiting, integration)
