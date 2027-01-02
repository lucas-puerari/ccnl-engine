"""The two service clocks of a run: ordinary service and service for increments.

Bancari ABI, pay day 27 March 2026: a fact of 60 months on 1 February 2026
counts 61 on the first of March.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EarnedIncrements,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.age.models import SeniorityAge
from italian_payroll_engine.seniority.clock.services import service_clocks
from italian_payroll_engine.seniority.freeze.models import SeniorityFreeze
from italian_payroll_engine.seniority.models import StepStart

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_PAY = date(2026, 3, 27)
_FEB = date(2026, 2, 1)
_HIRED = date(2005, 1, 1)
_FROZEN = SeniorityFreeze(valid_from=date(2013, 1, 1), valid_until=date(2014, 8, 1))


def _fact(
    months: int,
    as_of: date = _FEB,
    *,
    step_months_adjustment: int | None = None,
    apprenticeship_months: int | None = None,
    birth_date: date | None = None,
) -> SeniorityFact:
    return SeniorityFact(
        months,
        as_of,
        SenioritySource.EMPLOYER_RECORDS,
        step_months_adjustment=step_months_adjustment,
        apprenticeship_months=apprenticeship_months,
        birth_date=birth_date,
    )


def _abi(**increments: object) -> CCNL:
    """Return the ABI agreement with the given increment rules replaced.

    Returns:
        The agreement without its freeze unless the test states one.
    """
    ccnl = load_ccnl("bancari-abi")
    rules = ccnl.parameters.seniority_increments.model_copy(
        update={"freezes": (), "step_start": StepStart(), **increments}
    )
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": rules})
    return ccnl.model_copy(update={"parameters": parameters})


def _request(
    seniority: SeniorityFact | None,
    *,
    hired: date | None = _HIRED,
    contract: Permanent | Apprentice | None = None,
    enrolment: PensionFundEnrolment | None = None,
    ccnl: str = "bancari-abi",
    level: str = "3A4",
    run: date = _PAY,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(run.year, run.month),
        payment_date=run,
        ccnl_id=ccnl,
        level_code=level,
        employment_period=None if hired is None else EmploymentPeriod(hired),
        seniority=seniority,
        contract_type=Permanent() if contract is None else contract,
        pension_fund=NoPensionFund() if enrolment is None else enrolment,
    )


def _clocks(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    category: WorkerCategory | None = None,
    level: str = "3A4",
) -> tuple[int | None, int | None]:
    months, steps, _ = service_clocks(ccnl, request, category, _PAY, level)
    return months, steps


@pytest.mark.parametrize(("day", "steps"), [(1, 24), (15, 24), (16, 23)])
def test_first_fortnight_changes_only_the_step_clock(day: int, steps: int) -> None:
    """The fifteenth matures a step, without advancing ordinary service."""
    hired = date(2024, 3, day)
    rules = _abi(step_start=StepStart(default="half_month"))
    assert _clocks(rules, _request(_fact(0, hired), hired=hired)) == (
        24 if day == 1 else 23,
        steps,
    )


@pytest.mark.parametrize(
    ("fact", "clocks"),
    [
        (None, (None, None)),
        (_fact(60), (61, 61)),
        (_fact(60, step_months_adjustment=3), (61, 64)),
        (_fact(60, step_months_adjustment=-70), (61, 0)),
        (_fact(60, apprenticeship_months=12), (61, 67)),
    ],
    ids=["unknown", "plain", "advanced", "never-negative", "past-training"],
)
def test_the_increment_clock_adds_credit_and_adjustment(
    fact: SeniorityFact | None, clocks: tuple[int | None, int | None]
) -> None:
    """Half of 12 apprentice months is 6; neither moves the ordinary service."""
    assert _clocks(_abi(), _request(fact)) == clocks


def test_an_apprentice_takes_no_past_training_credit() -> None:
    """The credit is due after the apprenticeship, not during it."""
    request = _request(_fact(60, apprenticeship_months=12), contract=Apprentice(12))
    assert _clocks(_abi(), request) == (61, 61)


@pytest.mark.parametrize(
    ("hired", "hired_until", "months"),
    [
        (date(2005, 1, 1), None, 246),
        (date(2005, 1, 1), date(2010, 1, 1), 246),
        (date(2011, 1, 1), date(2010, 1, 1), 265),
        (None, date(2010, 1, 1), 246),
    ],
    ids=["everyone", "hired-before", "hired-after", "hire-unknown"],
)
def test_frozen_months_aged_after_the_fact_are_left_out(
    hired: date | None, hired_until: date | None, months: int
) -> None:
    """100 months in June 2012 age to 265; the freeze of 2013-14 takes 19."""
    freeze = _FROZEN.model_copy(update={"hired_until": hired_until})
    request = _request(_fact(100, date(2012, 6, 1)), hired=hired)
    assert _clocks(_abi(freezes=(freeze,)), request) == (months, months)


@pytest.mark.parametrize(("level", "months"), [("3A4", 174), ("3A3", 265)])
def test_a_level_may_start_counting_later(level: str, months: int) -> None:
    """Counting from 2020 for 3A4 removes the 91 months aged since June 2012."""
    ccnl = _abi(counted_from_by_level={"3A4": date(2020, 1, 1)})
    request = _request(_fact(100, date(2012, 6, 1)))
    assert _clocks(ccnl, request, level=level) == (months, months)


@pytest.mark.parametrize(
    ("category", "months"), [(WorkerCategory.OPERAIO, 96), (None, 110)]
)
def test_service_counts_from_the_age_of_the_clause(
    category: WorkerCategory | None, months: int
) -> None:
    """Eighteen in March 2018: 96 months by March 2026 for an operaio."""
    provenance = load_ccnl("bancari-abi").parameters.seniority_increments.provenance
    assert provenance is not None
    age = SeniorityAge(
        age=18,
        hired_from=date(2000, 1, 1),
        categories=(WorkerCategory.OPERAIO,),
        provenance=provenance,
    )
    request = _request(
        _fact(110, date(2026, 3, 1), birth_date=date(2000, 3, 1)),
        hired=date(2017, 1, 1),
    )
    assert _clocks(_abi(counted_from_age=age), request, category) == (months, months)


def test_increments_of_a_closed_cohort_are_kept_from_later_hires() -> None:
    """A hire of 2020 is outside the staff in service on 31 December 2018."""
    ccnl = _abi(hired_until=date(2018, 12, 31))
    request = _request(_fact(60), hired=date(2020, 1, 1))
    assert _clocks(ccnl, request) == (0, 0)


@pytest.mark.parametrize(
    ("timing", "anniversary", "months"),
    [
        (StepStart(), 15, 23),
        (StepStart(default=15), 15, 24),
        (StepStart(default=15), 16, 23),
        (StepStart(default="same_month"), 16, 24),
    ],
)
def test_a_month_completed_by_mid_month_counts(
    timing: StepStart, anniversary: int, months: int
) -> None:
    """Only the historical remaining-days rule keeps its legacy reference."""
    request = _request(_fact(23, date(2026, 2, anniversary)))
    ordinary = months if isinstance(timing.default, int) else 23
    assert _clocks(_abi(step_start=timing), request) == (ordinary, months)


@pytest.mark.parametrize(("last_day", "months"), [(9, 23), (10, 24)])
def test_remaining_days_clock_cannot_count_past_employment(
    last_day: int, months: int
) -> None:
    """Both legacy references use 23 months before March 10 and 24 on it."""
    start = date(2024, 3, 10)
    request = replace(
        _request(_fact(0, start)),
        employment_period=EmploymentPeriod(start, date(2026, 3, last_day)),
    )
    assert _clocks(_abi(step_start=StepStart(default=15)), request) == (months, months)


@pytest.mark.parametrize(
    ("category", "end", "steps"),
    [
        (None, None, 47),
        (WorkerCategory.OPERAIO, None, 47),
        (WorkerCategory.IMPIEGATO, None, 48),
        (WorkerCategory.IMPIEGATO, date(2026, 3, 14), 47),
        (WorkerCategory.IMPIEGATO, date(2026, 3, 15), 48),
        (WorkerCategory.IMPIEGATO, date(2026, 4, 1), 48),
    ],
)
def test_a_category_can_advance_only_its_steps(
    category: WorkerCategory | None, end: date | None, steps: int
) -> None:
    """Service reaches 48 months on 15 March; the employment end is inclusive."""
    timing = StepStart(by_category={WorkerCategory.IMPIEGATO: "same_month"})
    start = date(2022, 3, 15)
    request = replace(
        _request(_fact(0, start)), employment_period=EmploymentPeriod(start, end)
    )
    assert _clocks(_abi(step_start=timing), request, category) == (47, steps)


@pytest.mark.parametrize(
    ("given_day", "credited", "adjustment", "months"),
    [
        (14, 12, -1, 47),
        (15, 12, 0, 48),
        (15, 10, 0, 47),
        (15, 10, 1, 48),
    ],
)
def test_credit_and_adjustment_apply_to_the_same_month_clock(
    given_day: int, credited: int, adjustment: int, months: int
) -> None:
    """The March clock reaches 42, plus half the training and the adjustment."""
    request = _request(
        _fact(
            41,
            date(2026, 2, given_day),
            apprenticeship_months=credited,
            step_months_adjustment=adjustment,
        ),
        hired=None,
    )
    assert _clocks(_abi(step_start=StepStart(default="same_month")), request) == (
        41,
        months,
    )


@pytest.mark.parametrize(
    ("first", "last", "steps"),
    [
        (date(2026, 3, 15), date(2026, 4, 1), 47),
        (date(2026, 3, 16), date(2026, 4, 1), 47),
        (date(2026, 3, 1), date(2026, 3, 15), 48),
        (date(2026, 3, 1), date(2026, 3, 16), 48),
        (date(2026, 4, 1), date(2026, 5, 1), 48),
    ],
)
def test_same_month_freezes_count_from_the_start_month_to_the_end_month(
    first: date, last: date, steps: int
) -> None:
    """Start months are included, end months excluded on the calendar clock."""
    freeze = SeniorityFreeze(valid_from=first, valid_until=last)
    ccnl = _abi(step_start=StepStart(default="same_month"), freezes=(freeze,))
    assert _clocks(ccnl, _request(_fact(0, date(2022, 3, 15)))) == (47, steps)


@pytest.mark.parametrize("day", [1, 15, 28, 29, 30, 31])
def test_february_freeze_adjusted_clock_does_not_depend_on_the_hire_day(
    day: int,
) -> None:
    """The fifth step is at 192 months: 211 calendar months less 19 frozen."""
    start = date(2008, 7, day)
    request = _request(_fact(0, start), hired=start)
    ccnl = load_ccnl("bancari-abi")
    assert [
        service_clocks(ccnl, request, None, date(2026, m, 1), "3A1")[1]
        for m in (1, 2, 3)
    ] == [191, 192, 193]


@pytest.mark.parametrize(
    ("hire", "end", "steps"),
    [
        (date(2020, 2, 29), date(2025, 2, 27), 59),
        (date(2020, 2, 29), date(2025, 2, 28), 60),
        (date(2020, 2, 29), date(2025, 3, 1), 60),
        (date(2022, 3, 15), date(2026, 3, 14), 47),
        (date(2022, 3, 15), date(2026, 3, 15), 48),
        (date(2022, 3, 15), date(2026, 3, 16), 48),
        (date(2022, 3, 31), date(2026, 4, 29), 48),
        (date(2022, 3, 31), date(2026, 4, 30), 49),
        (date(2022, 3, 31), date(2026, 5, 1), 49),
    ],
)
def test_only_the_last_day_of_employment_checks_the_clamped_anniversary(
    hire: date, end: date, steps: int
) -> None:
    """A 29 February or 31st anniversary matures on a shorter month's last day."""
    year, month = (
        (2025, 2) if hire.year == 2020 else (2026, 3) if hire.day == 15 else (2026, 4)
    )
    pay = date(year, month, 1)
    request = replace(
        _request(_fact(0, hire), hired=hire, run=pay),
        employment_period=EmploymentPeriod(hire, end),
    )
    ccnl = load_ccnl("bancari-abi")
    assert service_clocks(ccnl, request, None, pay, "3A1")[1] == steps


@pytest.mark.parametrize("award_month", [2, 3, 4])
@pytest.mark.parametrize("adjustment", [-1, 0, 1])
@pytest.mark.parametrize("level", ["3A4", "QD3"])
def test_award_and_run_use_the_same_adjusted_calendar_clock(
    award_month: int,
    adjustment: int,
    level: str,
) -> None:
    """The step is due in March; the February freeze slows the nomination clock."""
    hired = date(2020, 1, 1)
    fact = replace(
        _fact(
            48 + award_month - 3 - 6 - adjustment,
            date(2026, award_month, 28),
            step_months_adjustment=adjustment,
            apprenticeship_months=12,
        ),
        earned=EarnedIncrements(0, Decimal(0)),
        promotion=SeniorityPromotion(date(2022, 2 + adjustment, 15), "QD2"),
    )
    freeze = SeniorityFreeze(valid_from=date(2026, 2, 1), valid_until=date(2026, 3, 1))
    freezes = (freeze,) if level == "QD3" else ()
    ccnl = _abi(step_start=StepStart(default="same_month"), freezes=freezes)
    request = _request(fact, hired=hired, level=level)
    assert service_clocks(ccnl, request, None, _PAY, level)[1:] == (
        48,
        (45 + award_month, 48),
    )
    assert service_clocks(ccnl, request, None, date(2026, 4, 1), level)[1:] == (
        49,
        (45 + award_month, 49),
    )


def test_a_freeze_stops_both_the_hire_award_and_the_run_until_service_resumes() -> None:
    """A 47-month fact set during a freeze reaches 48 the month after restart."""
    freeze = SeniorityFreeze(valid_from=date(2026, 1, 1), valid_until=date(2026, 3, 1))
    ccnl = _abi(step_start=StepStart(default="same_month"), freezes=(freeze,))
    fact = replace(_fact(47, date(2026, 2, 28)), earned=EarnedIncrements(0, Decimal(0)))
    request = _request(fact)
    assert service_clocks(ccnl, request, None, _PAY, "3A4")[1:] == (47, (47, 47))
    assert service_clocks(ccnl, request, None, date(2026, 4, 1), "3A4")[1:] == (
        48,
        (47, 48),
    )


@pytest.mark.parametrize(
    ("hired", "months"), [(date(2020, 1, 15), (47, 48)), (date(2020, 1, 16), (0, 0))]
)
def test_age_and_cohort_limit_both_the_award_and_run(
    hired: date,
    months: tuple[int, int],
) -> None:
    """The worker turned 18 in March 2022, but only the older hire is eligible."""
    provenance = load_ccnl("bancari-abi").parameters.seniority_increments.provenance
    assert provenance is not None
    ccnl = _abi(
        step_start=StepStart(default="same_month"),
        hired_until=date(2020, 1, 15),
        counted_from_age=SeniorityAge(
            age=18, hired_from=date(2020, 1, 1), provenance=provenance
        ),
    )
    fact = replace(
        _fact(60, date(2026, 2, 1), birth_date=date(2004, 3, 31)),
        earned=EarnedIncrements(0, Decimal(0)),
    )
    request = _request(fact, hired=hired)
    assert service_clocks(ccnl, request, None, _PAY, "3A4")[1:] == (months[1], months)


def test_nomination_restarts_in_its_month_and_an_older_award_uses_zero() -> None:
    """The hire clock runs in February; the new clock starts at zero in March."""
    fact = replace(
        _fact(83, date(2026, 2, 15)),
        promotion=SeniorityPromotion(date(2026, 3, 15), "QD2"),
        earned=EarnedIncrements(1, Decimal("109.61")),
    )
    ccnl = load_ccnl("bancari-abi")
    request = _request(fact, level="QD3")
    assert service_clocks(ccnl, request, None, date(2026, 2, 1), "QD3")[1:] == (
        83,
        (83, 83),
    )
    assert service_clocks(ccnl, request, None, date(2026, 3, 1), "QD3")[1:] == (
        0,
        (0, 0),
    )
    assert service_clocks(ccnl, request, None, date(2026, 4, 1), "QD3")[1:] == (
        1,
        (0, 1),
    )


@pytest.mark.parametrize(
    ("end", "steps"),
    [(date(2018, 7, 31), 47), (date(2018, 8, 1), 48), (date(2018, 8, 2), 48)],
)
def test_a_clock_started_during_the_freeze_matures_from_resumption(
    end: date,
    steps: int,
) -> None:
    """The hire was frozen from day one; four years from 1 August is 1 August."""
    hire = date(2013, 11, 15)
    pay = end.replace(day=1)
    request = replace(
        _request(_fact(0, hire), hired=hire, run=pay),
        employment_period=EmploymentPeriod(hire, end),
    )
    assert service_clocks(load_ccnl("bancari-abi"), request, None, pay, "3A1")[1:] == (
        steps,
        None,
    )


def test_legacy_nomination_prices_award_on_its_actual_day() -> None:
    """Legacy pay uses the first, but the stated award has reached the 15th."""
    fact = replace(
        _fact(84, date(2026, 3, 15)),
        promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
        earned=EarnedIncrements(1, Decimal("109.61")),
    )
    request = _request(fact, level="QD3")
    assert service_clocks(_abi(), request, None, _PAY, "QD3")[1:] == (47, (48, 47))


def test_same_month_january_effective_from_also_applies_at_the_award() -> None:
    """Only service through the previous December counts at either date."""
    fact = replace(
        _fact(48, date(2025, 12, 31)), earned=EarnedIncrements(0, Decimal(0))
    )
    ccnl = _abi(
        step_start=StepStart(default="same_month"), effective_from="next_january"
    )
    assert service_clocks(ccnl, _request(fact), None, _PAY, "3A4")[1:] == (48, (36, 48))


def test_next_january_keeps_only_the_months_of_the_past_year() -> None:
    """48 months in March 2026 were 45 on 31 December 2025."""
    ccnl = _abi(effective_from="next_january")
    assert _clocks(ccnl, _request(_fact(47))) == (48, 45)


def test_an_advance_of_the_fourteenth_counts_the_service_from_the_hire() -> None:
    """Federcasa: a May hire paid on the March tables has the months of May."""
    request = _request(
        _fact(10, date(2026, 3, 1)),
        hired=date(2026, 5, 1),
        ccnl="federcasa",
        level="A1",
        run=date(2026, 5, 27),
    )
    ccnl = load_ccnl("federcasa")
    assert service_clocks(ccnl, request, None, date(2026, 3, 1), "A1") == (12, 12, None)


@pytest.mark.parametrize(
    ("fact", "clocks"),
    [(_fact(60), (12, 0)), (None, (None, None))],
    ids=["converted", "unknown"],
)
def test_converted_increments_keep_the_service_of_the_request(
    fact: SeniorityFact | None, clocks: tuple[int | None, int | None]
) -> None:
    """Previambiente: 12 months served by the election but none awarded yet."""
    enrolment = PensionFundEnrolment(
        "PREVIAMBIENTE",
        Decimal("0.013"),
        tfr_to_fund=True,
        seniority_to_fund=True,
        seniority_converted_on=date(2022, 2, 1),
    )
    request = _request(
        fact,
        enrolment=enrolment,
        ccnl="igiene-ambientale-utilitalia",
        level="Q",
    )
    ccnl = load_ccnl("igiene-ambientale-utilitalia")
    assert _clocks(ccnl, request, level="Q") == clocks
