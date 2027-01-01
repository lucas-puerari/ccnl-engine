"""Who pays the days of a leave decides whether its month has a minimum.

INPS circ. 6/2026 par. 1: the minimum does not apply to a month whose pay an
insurer's benefit reduces.  Commercio level VII, 1,395.89 a month, below the
1,511.38 of 26 days, on March 2026.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
)
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal
_DAY, _NEXT = date(2026, 3, 10), date(2026, 3, 11)
_BORN = date(2026, 1, 15)
_NONE_TAKEN = ParentalLeaveTaken(0, 0, 0)


def _reason(result: PeriodResult) -> object:
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    return decision.inputs.get("minimum_base_reason")


def _march(event: WorkEvent) -> object:
    return _reason(
        commercio_run(event, level_code="7", category=WorkerCategory.OPERAIO)
    )


@pytest.mark.parametrize(
    "event",
    [
        MaternityLeaveEvent(date(2026, 3, 16), date(2026, 8, 15)),
        PaternityLeaveEvent((_DAY,)),
        ParentalLeaveEvent(_DAY, _NEXT, _BORN, _NONE_TAKEN),
        HourlyParentalLeaveEvent(
            (LeaveHours(_DAY, _D(4)), LeaveHours(_NEXT, _D(4))),
            _BORN,
            _NONE_TAKEN,
            _D(8),
        ),
        ExtraordinaryLeaveEvent(_DAY, _NEXT, _D("1395.89")),
        GenderViolenceLeaveEvent((_DAY,)),
        DisabilityPermitEvent((_DAY,)),
        NursingRestEvent((LeaveHours(_DAY, _D(2)),), _BORN),
        MilitaryRecallEvent(_DAY, _NEXT),
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 31)),
    ],
    ids=lambda event: type(event).__name__,
)
def test_a_day_an_insurer_pays_exempts_the_month(event: WorkEvent) -> None:
    """INPS or INAIL pays some time: 1,511.38 is not due."""
    assert _march(event) == "insurer_benefit_paid"


def test_the_days_the_firm_pays_are_days_paid() -> None:
    """The three days after an injury are the firm's: a full month."""
    injury = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 12))

    assert _march(injury) == "raised_to_minimum"


def test_the_parental_days_nobody_pays_leave_the_minimum_open() -> None:
    """Past the nine months of INPS, and with an income, no indemnity is due.

    Without the income INPS may still pay: who does is not known.
    """
    unknown = ParentalLeaveEvent(_DAY, _NEXT, _BORN, ParentalLeaveTaken(90, 60, 90))
    base = InpsSicknessBase(_D("1395.89"), _D(0), paid_days=26)
    known = replace(unknown, individual_income=_D(30000), parental_base_pay=base)

    assert _march(known) == "days_paid_by_nobody"
    assert _march(unknown) == "absence_in_month"


def test_the_year_plan_of_a_leaver_is_no_longer_refused() -> None:
    """Hired in 2025, out on 31 March 2026: March is raised by itself."""
    hired = date(2025, 1, 1)
    period = EmploymentPeriod(
        hired, date(2026, 3, 31), TerminationCause.RESIGNATION, just_cause=False
    )
    plan = CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="7",
            category=WorkerCategory.OPERAIO,
            contract_type=Permanent(),
            employment_period=period,
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
    )
    results = PayrollEngine.bundled().calculate_competence_year(plan).period_results

    assert [_reason(r) for r in results] == ["raised_to_minimum"] * 3
    codes = [{i.code for i in r.issues} for r in results]
    assert all("inps_minimum_base_undetermined" not in found for found in codes)
    assert ["inps_minimum_base_extra_month" in found for found in codes] == [
        False,
        False,
        True,
    ]
