"""When a fixed-term share is held back for an unknown streak of work.

Cooperative agricole art. 62: a fixed-term nursery worker takes the share only
after thirty continuous days of work with the employer.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

_UNKNOWN = CalculationIssue(
    "sickness_continuous_work_unknown",
    "State certified continuous work days with this employer before sickness.",
    CalculationStatus.PROVISIONAL,
    fact="continuous_work_days_before",
    capability="sickness",
)


def _issues(streak: int | None, recognized: bool | None) -> list[CalculationIssue]:
    episode = SicknessEpisode(
        "s",
        date(2026, 3, 9),
        date(2026, 3, 12),
        continuous_work_days_before=streak,
        inps_recognized=recognized,
        contractual_daily_wage_by_year={2026: Decimal(80)},
    )
    result = commercio_run(
        episode,
        ccnl_id="cooperative-consorzi-agricoli",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"florovivaista"}),
        contract_type=FixedTerm(planned_months=12),
        employment_period=EmploymentPeriod(date(2025, 10, 1)),
        employer=replace(EMPLOYER, extra_legem_fund_member=False),
    )
    return [i for i in result.issues if i.code == _UNKNOWN.code]


@pytest.mark.parametrize(
    ("streak", "recognized", "issues"),
    [
        (None, True, [_UNKNOWN]),
        (None, None, [_UNKNOWN]),
        (None, False, []),
        (29, True, []),
    ],
)
def test_only_an_unstated_streak_that_could_pay_is_asked_for(
    streak: int | None, recognized: bool | None, issues: list[CalculationIssue]
) -> None:
    """A refused episode pays nothing whatever the streak."""
    assert _issues(streak, recognized) == issues
