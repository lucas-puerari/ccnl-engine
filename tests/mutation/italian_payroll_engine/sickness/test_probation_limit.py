"""The probation is not asked of a worker hired long before the illness.

Cooperative sociali pays the sickness after the periodo di prova.  Sick
from 7 to 18 September 2026, with the end of the probation not stated: the
six months of D.Lgs. 104/2022 art. 7 c. 1 are over for a hire of 7 March
2026 and not for one of 8 March.  The amounts are the same: the treatment is
paid while the question is open.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

_SICK = SicknessEpisode("s", date(2026, 9, 7), date(2026, 9, 18))
_ASKED = "sickness_probation_unknown"
_NOTICE = "sickness_probation_extension_unknown"


def _run(hired: date, weekly_hours: int = 38) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 9),
            payment_date=date(2026, 9, 27),
            employment=Employment(
                ccnl_id="cooperative-sociali",
                level_code="C1",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                weekly_hours=WeeklyHours(Decimal(weekly_hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(38)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(_SICK,)),
        )
    )


def _probation(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues} & {_ASKED, _NOTICE}


@pytest.mark.parametrize(
    ("hired", "weekly_hours", "expected"),
    [
        pytest.param(date(2026, 3, 8), 38, {_ASKED}, id="last-day"),
        pytest.param(date(2026, 3, 7), 38, {_NOTICE}, id="day-after"),
        pytest.param(date(2024, 1, 1), 38, set(), id="years-ago"),
        pytest.param(date(2024, 1, 1), 3, {_ASKED}, id="three-hours-a-week"),
    ],
)
def test_the_question_ends_six_months_after_the_hire(
    hired: date, weekly_hours: int, expected: set[str]
) -> None:
    """The missing fact, then the notice, then nothing."""
    result = _run(hired, weekly_hours)

    assert _probation(result) == expected
    blocked = "probation_until" in {b.detail for b in result.blockers}
    assert blocked is (expected == {_ASKED})
