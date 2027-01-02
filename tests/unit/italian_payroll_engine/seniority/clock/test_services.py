"""The two service clocks of a run: ordinary service and service for increments.

Bancari ABI, pay day 27 March 2026: a fact of 60 months on 1 February 2026
counts 61 on the first of March.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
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
        update={"freezes": (), **increments}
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
    return service_clocks(ccnl, request, category, _PAY, level)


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


@pytest.mark.parametrize(("days", "months"), [(None, 23), (15, 24)])
def test_a_month_completed_by_mid_month_counts(days: int | None, months: int) -> None:
    """23 months on 15 February are 24 on 15 March."""
    request = _request(_fact(23, date(2026, 2, 15)))
    assert _clocks(_abi(mid_month_days=days), request) == (months, months)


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
    assert service_clocks(ccnl, request, None, date(2026, 3, 1), "A1") == (12, 12)


@pytest.mark.parametrize(
    ("fact", "clocks"),
    [(_fact(60), (12, 12)), (None, (None, None))],
    ids=["converted", "unknown"],
)
def test_converted_increments_keep_the_service_of_the_request(
    fact: SeniorityFact | None, clocks: tuple[int | None, int | None]
) -> None:
    """Previambiente: 60 months in February 2026 were 12 in February 2022."""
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
