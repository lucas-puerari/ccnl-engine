"""Hand oracle: the Ceramica gratifica feriale (art. 44).

"Nel corso del mese di luglio sarà corrisposta ai lavoratori una gratifica
feriale nella misura del 12% del totale di minimo contrattuale e IPO", in
twelfths for a start or an end within the year from 1 July to 30 June, a
fraction of a month over 15 days counting whole.  Tables from 1 July 2026:

- industria C1: 2,133.51 + IPO 123.03 = 2,256.54; x 12% = 270.7848 -> 270.78;
- industria F: 1,625.62, no IPO; x 12% = 195.0744 -> 195.07;
- sanitaria A: 2,340.51 + IPO 391.28 = 2,731.79; x 12% = 327.8148 -> 327.81;
- C1 at 20 of 40 hours: 1,128.27 x 12% = 135.3924 -> 135.39;
- C1 apprentice at 95%: 2,143.71 x 12% = 257.2452 -> 257.25;
- C1 hired 10 March 2026: March (22 days) to June, 4/12: 90.2616 -> 90.26;
- hired 15 June: June has 16 days, 1/12: 22.5654 -> 22.57; 16 June: none;
- C1 ended 20 October 2026: July to October, 4/12 on the October run: 90.26;
- C1 ended 20 July 2026: the year to June and July, 13/12: 293.3502 -> 293.35.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment, PeriodFacts
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.validators import reconcile
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_INDUSTRIA = "ceramica-industria-confindustria"
_SANITARIA = "ceramica-sanitaria-stoviglieria-confindustria"
_SINCE_2020 = date(2020, 1, 1)


def _request(
    month: int,
    level: str = "C1",
    ccnl: str = _INDUSTRIA,
    period: EmploymentPeriod | None = None,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        ccnl_id=ccnl,
        level_code=level,
        opening_state=PeriodState.zero(),
        employment_period=period,
    )


def _calc(request: PeriodCalculationRequest) -> PeriodResult:
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _result(
    month: int,
    level: str = "C1",
    ccnl: str = _INDUSTRIA,
    period: EmploymentPeriod | None = None,
) -> PeriodResult:
    return _calc(_request(month, level, ccnl, period))


def _bonus(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("holiday_bonus")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "amount"),
    [
        (_INDUSTRIA, "C1", "270.78"),
        (_INDUSTRIA, "F", "195.07"),
        (_SANITARIA, "A", "327.81"),
    ],
    ids=[f"{_INDUSTRIA}-C1", f"{_INDUSTRIA}-F", f"{_SANITARIA}-A"],
)
def test_july_pays_twelve_percent_of_minimo_and_ipo(
    ccnl: str, level: str, amount: str
) -> None:
    """A whole year of service: 12% of the minimo and the IPO in July."""
    assert _bonus(_result(7, level, ccnl)) == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl", "level", "quota"),
    [
        pytest.param(
            _INDUSTRIA,
            "C1",
            "104.35",
            marks=pytest.mark.census(_INDUSTRIA),
            id=_INDUSTRIA,
        ),
        pytest.param(
            _SANITARIA,
            "A",
            "134.28",
            marks=pytest.mark.census(_SANITARIA),
            id=_SANITARIA,
        ),
    ],
)
@pytest.mark.parametrize(
    "period",
    [
        EmploymentPeriod(date(2026, 7, 17)),
        EmploymentPeriod(date(2026, 7, 16)),
        EmploymentPeriod(_SINCE_2020, date(2026, 9, 15)),
        EmploymentPeriod(_SINCE_2020, date(2026, 9, 16)),
    ],
    ids=["entry-15", "entry-16", "exit-15", "exit-16"],
)
def test_august_quota_does_not_import_twelfths(
    ccnl: str, level: str, quota: str, period: EmploymentPeriod
) -> None:
    """The August base includes IPO and, at Sanitaria A, EUR 172 EAR."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.sunday_holidays is not None
    clause = work.sunday_holidays.ex_november_fourth
    assert clause is not None
    assert clause.part_year_reading is not None
    assert clause.provenance.status == "verified"
    assert clause.part_year_reading.status == "derived"
    result = _result(8, level, ccnl, period)
    (decision,) = [d for d in result.decisions if d.reason_code == "ex_november_fourth"]
    assert decision.amount == Decimal(quota)
    (notice,) = (i for i in result.issues if i.code == "ex_november_fourth_full_quota")
    assert not notice.blocks


def test_the_earning_and_its_decision() -> None:
    """A fixed allowance of the payslip, with the months and the base."""
    result = _result(7)
    (item,) = [i for i in result.pay_items if i.item_id.startswith("holiday_bonus")]
    assert item.kind == "fixed_allowance_earning"
    assert item.allowance_code == "GRATIFICA_FERIALE"
    assert item.quantity == Decimal(12)
    assert item.source == "Gratifica feriale: 12/12"
    (decision,) = [d for d in result.decisions if d.reason_code == "holiday_bonus_paid"]
    assert decision.status is CalculationStatus.FINAL
    assert decision.capability == "base_salary"
    assert decision.rule.endswith(":parameters.holiday_bonus")
    assert decision.inputs == {
        "months": "12",
        "monthly": Decimal("2256.54"),
        "rate": "0.12",
    }
    assert decision.amount == Decimal("270.78")
    assert decision.source is not None
    assert decision.source.section == "Art. 44 - Gratifica feriale"
    (line,) = [
        line
        for line in result.payslip_lines()
        if line.voce == "fixed_allowance_earning:GRATIFICA_FERIALE"
    ]
    assert (line.description, line.earning) == (
        "Gratifica feriale: 12/12",
        Decimal("270.78"),
    )
    assert reconcile(result, PeriodState.zero()).ok


def test_in_the_gross_and_the_tfr_base() -> None:
    """Ordinary pay: the July gross holds it, the TFR base too."""
    july, june = _result(7), _result(6)
    assert july.period_gross == Decimal("2256.54") + Decimal("270.78")
    (tfr,) = [d for d in july.decisions if d.capability == "tfr"]
    assert tfr.inputs["base"] == Decimal("2527.32")
    assert _bonus(june) == 0


def test_part_time_on_the_part_time_minimo() -> None:
    """20 of 40 hours: 12% of half the minimo and IPO."""
    request = replace(
        _request(7),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    result = _calc(request)
    assert _bonus(result) == Decimal("135.39")


def test_apprentice_on_ninety_five_percent() -> None:
    """The apprentice's minimo and IPO are 95% of the level's."""
    result = _calc(replace(_request(7), contract_type=Apprentice(months_elapsed=10)))
    assert _bonus(result) == Decimal("257.25")


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        (date(2026, 3, 10), "90.26"),
        (date(2026, 6, 15), "22.57"),
        (date(2026, 6, 16), "0"),
        (date(2026, 7, 1), "0"),
    ],
    ids=["10-march", "15-june", "16-june", "1-july"],
)
def test_mid_year_hire_paid_its_twelfths(hired: date, amount: str) -> None:
    """A month counts with more than 15 days of service in it."""
    assert _bonus(_result(7, period=EmploymentPeriod(started_on=hired))) == Decimal(
        amount
    )


def test_termination_pays_the_months_since_july() -> None:
    """Ended 20 October: July to October on the October run, none before."""
    period = EmploymentPeriod(started_on=_SINCE_2020, ended_on=date(2026, 10, 20))
    assert _bonus(_result(10, period=period)) == Decimal("90.26")
    assert _bonus(_result(9, period=period)) == 0


def test_termination_in_july_pays_the_year_and_july() -> None:
    """Ended 20 July: the year to June and the July twelfth."""
    period = EmploymentPeriod(started_on=_SINCE_2020, ended_on=date(2026, 7, 20))
    result = _result(7, period=period)
    assert _bonus(result) == Decimal("293.35")
    assert reconcile(result, PeriodState.zero()).ok


def test_termination_on_30_june_pays_the_whole_year_in_june() -> None:
    """Ended 30 June: the June run pays the year on the June tables."""
    period = EmploymentPeriod(started_on=_SINCE_2020, ended_on=date(2026, 6, 30))
    june = _result(6, period=period)
    (decision,) = [d for d in june.decisions if d.reason_code == "holiday_bonus_paid"]
    assert decision.inputs["months"] == "12"
    assert _bonus(june) == Decimal("264.25")


def test_hired_and_ended_before_july() -> None:
    """Hired 10 March and ended 30 June: the June run pays 4/12 on June tables."""
    period = EmploymentPeriod(started_on=date(2026, 3, 10), ended_on=date(2026, 6, 30))
    assert _bonus(_result(6, period=period)) == Decimal("88.08")


def test_unstated_suspension_makes_it_provisional() -> None:
    """An absence whose suspension is not stated may cost the October month."""
    period = EmploymentPeriod(started_on=_SINCE_2020, ended_on=date(2026, 10, 20))
    absence = AbsenceEvent(
        event_date=date(2026, 10, 1),
        end_date=date(2026, 10, 10),
        hours=Decimal(64),
        hourly_rate=Decimal(10),
    )
    result = _calc(replace(_request(10, period=period), events=(absence,)))
    (decision,) = [d for d in result.decisions if d.reason_code == "holiday_bonus_paid"]
    assert decision.status is CalculationStatus.PROVISIONAL
    assert _bonus(result) == Decimal("90.26")


def test_suspending_absence_takes_the_month_out() -> None:
    """Ten suspended days leave October 10 days: July to September, 3/12."""
    period = EmploymentPeriod(started_on=_SINCE_2020, ended_on=date(2026, 10, 20))
    absence = AbsenceEvent(
        event_date=date(2026, 10, 1),
        end_date=date(2026, 10, 10),
        hours=Decimal(64),
        hourly_rate=Decimal(10),
        suspends_accrual=True,
    )
    assert _bonus(
        _calc(replace(_request(10, period=period), events=(absence,)))
    ) == Decimal("67.70")


def test_no_bonus_on_an_extra_month_run() -> None:
    """The tredicesima run pays no gratifica feriale."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 18),
        ccnl_id=_INDUSTRIA,
        level_code="C1",
        opening_state=PeriodState.zero(),
        run=PayrollRun.thirteenth(2026, 12),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert _bonus(result) == 0


def test_other_ccnl_pays_none() -> None:
    """A CCNL without the clause pays no gratifica feriale in July."""
    result = _result(7, level="C1", ccnl="grafica-editoria-aieg")
    assert _bonus(result) == 0


def test_termination_run_pays_when_the_regular_run_did_not() -> None:
    """A termination run of October pays the twelfths once."""
    period = EmploymentPeriod(started_on=_SINCE_2020, ended_on=date(2026, 10, 20))
    termination = PayrollRun(run_kind=RunKind.TERMINATION, month=10, year=2026)
    request = replace(_request(10, period=period), run=termination)
    alone = _calc(request)
    regular = _result(10, period=period)
    after = _calc(replace(request, opening_state=regular.closing_state))
    assert _bonus(alone) == Decimal("90.26")
    assert _bonus(after) == 0


def test_year_pays_it_once_in_the_july_run() -> None:
    """Hired 1 January 2026: the July run pays 6/12, no other run of the year.

    2,256.54 x 12% x 6 / 12 = 135.3924 -> 135.39.
    """
    employment = Employment(
        ccnl_id=_INDUSTRIA,
        level_code="C1",
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        tfr_treasury_fund=False,
        employment_period=EmploymentPeriod(started_on=date(2026, 1, 1)),
    )
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=employment,
            employer=EMPLOYER,
            current_year=employment_only(),
        )
    )
    paid = {
        str(r.run.run_id): _bonus(r)
        for r in year.period_results
        if r.run is not None and _bonus(r)
    }
    assert paid == {"2026-07-regular": Decimal("135.39")}


def _july_of_plan(ccnl: str, level: str, suspends: bool | None) -> PeriodResult:
    employment = Employment(
        ccnl_id=ccnl,
        level_code=level,
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        tfr_treasury_fund=False,
        employment_period=EmploymentPeriod(started_on=date(2026, 1, 1)),
    )
    absence = AbsenceEvent(
        event_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        hours=Decimal(176),
        hourly_rate=Decimal(10),
        suspends_accrual=suspends,
    )
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=employment,
            employer=EMPLOYER,
            current_year=employment_only(),
            periods={3: PeriodFacts(events=(absence,))},
        )
    )
    return next(
        r
        for r in year.period_results
        if r.run is not None and str(r.run.run_id) == "2026-07-regular"
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "suspends", "amount"),
    [
        # 2,256.54 x 12% x 5 / 12 = 112.827 -> 112.83.
        (_INDUSTRIA, "C1", True, "112.83"),
        (_INDUSTRIA, "C1", False, "135.39"),
        # 2,731.79 x 12% x 5 / 12 = 136.5895 -> 136.59.
        (_SANITARIA, "A", True, "136.59"),
        (_SANITARIA, "A", False, "163.91"),
    ],
)
def test_year_counts_a_suspending_absence_of_an_earlier_month(
    ccnl: str, level: str, *, suspends: bool, amount: str
) -> None:
    """Absent for the whole of March: the July run of the plan sees it.

    Hired 1 January 2026, six twelfths; a suspending March leaves five, an
    absence that does not suspend (or one art. 44 c. 3 protects) six.
    """
    july = _july_of_plan(ccnl, level, suspends)
    assert _bonus(july) == Decimal(amount)


def test_year_marks_an_unstated_suspension_of_an_earlier_month() -> None:
    """March without suspends_accrual: six twelfths paid, provisionally."""
    july = _july_of_plan(_INDUSTRIA, "C1", None)
    (decision,) = [d for d in july.decisions if d.reason_code == "holiday_bonus_paid"]
    assert decision.status is CalculationStatus.PROVISIONAL
    assert _bonus(july) == Decimal("135.39")
