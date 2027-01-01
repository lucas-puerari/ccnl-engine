"""The hours of the paid study permits against the CCNL allowance.

Commercio (2026 text): art. 169 c. 2, 40 hours a year to prepare the exams;
art. 174, at most 150 hours a head in three years; art. 95 sizes both for a
part-time worker by art. 88, the reduced over the full weekly hours: at 20
of 40 hours, 20 a year and 75 in three years; at 30 of 40, 30 and 112.5.
The hours are in the monthly pay: level 4 in March 2026, 1,783.75.
"""

from __future__ import annotations

from dataclasses import replace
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
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)
_HIRED = date(2026, 1, 1)
_PAY = Decimal("1783.75")
_EXAM = StudyPermitKind.EXAM_PREPARATION
_STUDY = StudyPermitKind.RIGHT_TO_STUDY
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED, None),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    pension_fund=NoPensionFund(),
    roles=frozenset(),
)
_EMPLOYER = EmployerProfile(headcount=Headcount(20), provincial_pay_element=False)


def _part_time(hours: int) -> Employment:
    return replace(
        _EMPLOYMENT,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )


def _run(*events: object, employment: Employment = _EMPLOYMENT) -> PeriodResult:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=_EMPLOYER,
            facts=PeriodFacts(events=events),  # type: ignore[arg-type]
        )
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("kind", "hours"), [(_EXAM, 40), (_STUDY, 150)])
def test_the_whole_allowance_keeps_the_month_whole(
    kind: StudyPermitKind, hours: int
) -> None:
    """Every hour granted, in one month: gross and net do not move."""
    plain = _run()
    result = _run(StudyPermitEvent(_DAY, kind, Decimal(hours)))

    assert result.period_gross == plain.period_gross == _PAY
    assert result.period_net == plain.period_net
    assert result.ledger_entries == plain.ledger_entries


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("weekly", "kind", "granted", "years"),
    [
        (40, _EXAM, "40", 1),
        (20, _EXAM, "20", 1),
        (30, _EXAM, "30", 1),
        (40, _STUDY, "150", 3),
        (20, _STUDY, "75", 3),
        (30, _STUDY, "112.5", 3),
    ],
)
def test_a_part_timer_has_the_hours_in_proportion(
    weekly: int, kind: StudyPermitKind, granted: str, years: int
) -> None:
    """The last hour granted passes, a quarter of an hour more is refused."""
    employment = _part_time(weekly)
    hours, before = Decimal(granted) - 4, Decimal(4)
    result = _run(StudyPermitEvent(_DAY, kind, hours, before), employment=employment)
    (decision,) = [
        d
        for d in result.decisions
        if d.capability == "leave" and d.rule.endswith(f"study_permits.{kind}")
    ]

    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "paid_in_monthly_pay"
    assert decision.amount == 0
    assert decision.inputs == {
        "kind": str(kind),
        "hours": hours,
        "hours_taken_before": before,
        "hours_granted": Decimal(granted),
        "years": Decimal(years),
    }
    assert decision.source is not None
    assert "Art. 95" in str(decision.source.section)
    over = StudyPermitEvent(_DAY, kind, hours + Decimal("0.25"), before)
    with pytest.raises(InvalidInputError):
        _run(over, employment=employment)


def test_unstated_full_time_hours_block_the_run() -> None:
    """Without the full week the proportion is unknown: the run is not final."""
    unknown = replace(_EMPLOYMENT, weekly_hours=WeeklyHours(Decimal(20)))
    result = _run(StudyPermitEvent(_DAY, _EXAM, Decimal(40)), employment=unknown)
    blockers = {i.fact for i in result.issues if i.blocks}

    assert "full_time_weekly_hours" in blockers
