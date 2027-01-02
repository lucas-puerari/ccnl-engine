"""Distribuzione cooperativa: the thirteenth is the pay of November.

Text of 22 December 2011 (CNEL 92765) art. 190 c. 1, p. 102: "un importo pari ad
una mensilità della retribuzione di fatto di cui all'art. 184 [...] nella misura
dovuta al lavoratore nel mese di novembre".

From 1 November 2026 level 4 has 1,271.43 + 524.49 + 3.10 = 1,799.02 a month and
level 3 has 1,474.52 + 528.28 + 3.10 = 2,005.90.  A step of level 4 is 19.93.
"""

from __future__ import annotations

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
    PayrollRun,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    HigherDuties,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    CCNL,
    items,
    run,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_NOTICE = "extra_month_level_after_its_pay"


@pytest.mark.parametrize(
    ("since", "thirteenth", "december"),
    [
        (date(2023, 11, 10), "1799.02", "1818.95"),
        (date(2023, 10, 10), "1818.95", "1818.95"),
    ],
)
def test_a_step_from_december_is_not_in_the_thirteenth(
    since: date, thirteenth: str, december: str
) -> None:
    """Three years on 10 November pay the step from 1 December, after the pay.

    On 10 October they pay it from 1 November: 1,799.02 + 19.93 = 1,818.95.
    """
    worker = {
        "seniority": SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
        "employment_period": EmploymentPeriod(since),
    }

    extra = run(12, payroll=_THIRTEENTH, employment=worker)
    month = run(12, employment=worker)

    assert extra.period_gross == Decimal(thirteenth)
    pay = ("base_salary", "seniority", "CONTINGENZA", "TERZO_ELEMENTO")
    paid = [v for part in pay for v in items(month, part).values()]
    assert sum(paid, Decimal(0)) == Decimal(december)


def _year(change: EmploymentChange) -> PeriodResult:
    """Return the thirteenth of a year with ``change``, hired in 2020 at level 4.

    Returns:
        The result of the extra month.
    """
    plan = CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=CCNL,
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            weekly_hours=WeeklyHours(Decimal(38)),
            full_time_weekly_hours=WeeklyHours(Decimal(38)),
            seniority=new_hire(2026),
            pension_fund=NoPensionFund(),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        employment_changes=(change,),
    )
    result = PayrollEngine.bundled().calculate_competence_year(plan)
    return next(r for r in result.period_results if r.run == _THIRTEENTH)


@pytest.mark.parametrize(
    ("on", "gross"), [(date(2026, 12, 1), "1799.02"), (date(2026, 11, 1), "2005.90")]
)
def test_a_level_from_december_is_not_in_the_thirteenth(on: date, gross: str) -> None:
    """Level 3 from 1 December pays 2,005.90 in the month, 1,799.02 in the extra."""
    result = _year(EmploymentChange(on, level_code="3"))

    assert result.period_gross == Decimal(gross)
    assert _NOTICE not in {n.code for n in result.notices}


def test_the_hours_of_december_weigh_one_twelfth() -> None:
    """19 hours from 1 December: 1,799.02 x (11 + 0.5) / 12 = 1,724.06."""
    result = _year(
        EmploymentChange(date(2026, 12, 1), weekly_hours=WeeklyHours(Decimal(19)))
    )

    assert result.period_gross == Decimal("1724.06")


@pytest.mark.parametrize(
    ("since", "gross"), [(date(2026, 12, 1), "1799.02"), (date(2026, 11, 1), "2005.90")]
)
def test_the_higher_duties_of_december_are_not_in_it(since: date, gross: str) -> None:
    """2,005.90 - 1,799.02 = 206.88 only for duties already held in November."""
    duties = (HigherDuties("3", started_on=since),)
    result = run(12, payroll=_THIRTEENTH, employment={"higher_duties": duties})

    assert result.period_gross == Decimal(gross)


def test_a_hire_of_december_is_paid_at_his_own_month() -> None:
    """One twelfth of 1,799.02: no pay of November to take it from."""
    result = run(
        12,
        payroll=_THIRTEENTH,
        hired=date(2026, 12, 1),
        employment={
            "seniority": SeniorityFact.since(
                date(2026, 12, 1), SenioritySource.EMPLOYER_RECORDS
            )
        },
    )

    assert result.period_gross == Decimal("149.92")


@pytest.mark.parametrize(
    ("started", "noticed"), [(date(2026, 12, 1), True), (date(2026, 11, 30), False)]
)
def test_a_single_run_at_the_level_of_december_says_so(
    started: date, *, noticed: bool
) -> None:
    """The caller states the level of the run: that of November is due."""
    result = run(
        12,
        level="3",
        payroll=_THIRTEENTH,
        employment={"level_started_on": started},
    )

    assert (_NOTICE in {n.code for n in result.notices}) is noticed
