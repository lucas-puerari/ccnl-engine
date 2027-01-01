"""The facts of the employment a run asks for when they are not stated.

Four facts are checked here, each with its own rule:

- the full time of contracted hours (D.Lgs. 81/2015 art. 7 c. 2);
- the deduction days of an absence, which only a withholding employer needs;
- the level-tenure allowance, whose threshold is 96 completed months at the
  level, counted from the hire on the first day of the run (marittimi level
  IV, January 2026): the level date is asked only when the hire allows it;
- the start at an entry level with a wait, from the hire, unless the hire is
  recent enough or the level opens a chain (metalmeccanico artigianato
  art. 17, vigilanza privata ASSIV level 5).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import regular_period

_CRAFTS = "metalmeccanico-artigianato"
_STEP_UNKNOWN = "entry_level_category_unknown"
_START_UNKNOWN = "entry_level_start_unknown"


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


def _crafts(
    category: WorkerCategory | None,
    hired: date | None,
    month: tuple[int, int],
    started: date | None = None,
) -> PeriodResult:
    """Return the regular run of a sixth-level craft metalworker.

    Returns:
        The period result of the run of ``month``.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(*month),
            payment_date=date(*month, 27),
            employment=Employment(
                ccnl_id=_CRAFTS,
                roles=frozenset(),
                level_code="6",
                category=category,
                contract_type=Permanent(),
                employment_period=(
                    None if hired is None else EmploymentPeriod(hired, None)
                ),
                seniority=(
                    None
                    if hired is None
                    else SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                level_started_on=started,
            ),
            employer=EmployerProfile(headcount=Headcount(8)),
        )
    )


def _marittimi(hired: date) -> PeriodResult:
    """Return the January 2026 run of a level IV officer without the level date.

    Returns:
        The period result, the level-tenure allowance being the only gate.
    """
    return regular_period(
        employment=Employment(
            ccnl_id="marittimi-industria-armatoriale",
            level_code="IV",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(started_on=hired),
            pension_fund=NoPensionFund(),
            seniority=SeniorityFact(
                150, date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            level_started_on=None,
        )
    )


def _assiv(hired: date) -> PeriodResult:
    """Return the January 2026 run of a level 5 guard, level start unstated.

    Returns:
        The period result of the run.
    """
    return regular_period(
        ccnl_id="vigilanza-privata-assiv",
        employment=Employment(
            ccnl_id="vigilanza-privata-assiv",
            level_code="5",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(started_on=hired),
            pension_fund=NoPensionFund(),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            level_started_on=None,
        ),
    )


def test_contracted_hours_without_a_full_time_are_asked_as_base_salary() -> None:
    """Twenty weekly hours and no full time: asked, on the base salary."""
    result = commercio_run(weekly_hours=WeeklyHours(Decimal(20)))
    (issue,) = [i for i in result.issues if i.code == "full_time_hours_unknown"]

    assert issue.capability == "base_salary"
    assert issue.fact == "full_time_weekly_hours"
    assert issue.status is CalculationStatus.INCOMPLETE


def test_an_absence_without_its_no_pay_statement_is_asked() -> None:
    """A withholding employer needs the deduction days: asked, on the IRPEF."""
    result = commercio_run(AbsenceEvent(date(2026, 3, 10), Decimal(8), working_days=1))
    (issue,) = [i for i in result.issues if i.code == "deduction_days_unknown"]

    assert issue.capability == "irpef"
    assert issue.fact == "no_pay_due"
    assert issue.status is CalculationStatus.INCOMPLETE


def test_a_non_withholding_employer_is_not_asked_for_the_deduction_days() -> None:
    """A domestic employer withholds nothing: the same absence asks nothing."""
    hours = WeeklyHours(Decimal(40))
    result = regular_period(
        events=(AbsenceEvent(date(2026, 1, 10), Decimal(8), working_days=1),),
        contributable_hours=ContributableHours(Decimal(86)),
        employment=Employment(
            ccnl_id="lavoro-domestico-non-convivente",
            level_code="B",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(started_on=date(2025, 1, 1)),
            pension_fund=NoPensionFund(),
            seniority=SeniorityFact.since(
                date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            weekly_hours=hours,
            full_time_weekly_hours=hours,
        ),
    )

    assert "deduction_days_unknown" not in _codes(result)


def test_a_hire_with_96_months_on_the_first_day_asks_the_level_date() -> None:
    """Hired on 1 January 2018: 96 completed months on 1 January 2026.

    The threshold is 96 months at the level and the hire cannot rule the
    allowance out, so the level date is asked, as base salary.
    """
    result = _marittimi(date(2018, 1, 1))
    (issue,) = [i for i in result.issues if i.code == "level_service_unknown"]

    assert issue.capability == "base_salary"


def test_a_hire_on_the_sixteenth_rules_the_allowance_out() -> None:
    """Hired on 16 January 2018: 95 completed months on 1 January 2026, below 96.

    The level cannot predate the hire, so the level date is not asked.
    """
    assert "level_service_unknown" not in _codes(_marittimi(date(2018, 1, 16)))


def test_the_start_is_asked_without_an_employment_period() -> None:
    """No hire known: a level with a wait cannot prove the months, so asked."""
    result = _crafts(WorkerCategory.OPERAIO, None, (2026, 11))

    assert _START_UNKNOWN in _codes(result)


def test_a_chain_entry_hired_long_ago_is_not_asked_for_the_start() -> None:
    """Hired on 1 December 2022 at level 6, which opens a chain: no start asked.

    Forty-six months at the level are past the 24 months of its wait.
    """
    result = _crafts(WorkerCategory.OPERAIO, date(2022, 12, 1), (2026, 10))

    assert _START_UNKNOWN not in _codes(result)


def test_a_hire_long_ago_at_a_stepped_level_is_asked_for_the_start() -> None:
    """Hired on 1 June 2013 at level 5: the wait is 18 months, long passed.

    January 2026 is more than 18 months after the hire: the start is asked.
    """
    assert _START_UNKNOWN in _codes(_assiv(date(2013, 6, 1)))


def test_a_recent_hire_at_a_stepped_level_is_not_asked_for_the_start() -> None:
    """Hired on 1 June 2025 at level 5: seven months, within the 18-month wait.

    The worker is still on the level he was hired on: no start is asked.
    """
    assert _START_UNKNOWN not in _codes(_assiv(date(2025, 6, 1)))
