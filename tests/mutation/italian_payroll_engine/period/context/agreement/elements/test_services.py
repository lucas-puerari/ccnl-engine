"""Pay-element context uses the worker's hours and the dated divisor."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.compensation.elastic_allowance.rules import ALLOWANCE_CODE
from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employer.option.models import INTEGRATIVE
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    FixedTerm,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.agreement.elements.services import (
    _daily_hours,
    with_pay_elements,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork
from tests.mutation.italian_payroll_engine.territorial.builders import (
    element,
    series,
    table,
)

_DAY = date(2026, 3, 1)


def _request() -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=_DAY,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
    )


def test_daily_hours_prefers_part_time_weekly_hours() -> None:
    """Twenty-four hours over six days gives four hours, not six."""
    request = replace(
        _request(),
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert _daily_hours(load_ccnl("commercio-confcommercio"), request, _DAY) == Decimal(
        4
    )


def test_daily_hours_uses_full_time_when_worker_hours_not_stated() -> None:
    """Thirty-six hours over six days gives six hours."""
    request = replace(_request(), full_time_weekly_hours=WeeklyHours(Decimal(36)))
    assert _daily_hours(load_ccnl("commercio-confcommercio"), request, _DAY) == Decimal(
        6
    )


def test_daily_hours_uses_divisor_when_weekly_hours_unknown() -> None:
    """A monthly divisor of 156 over 26 days gives six hours."""
    ccnl = load_ccnl("commercio-confcommercio")
    divisor = TimeSeries(
        periods=(ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(156)),)
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"hourly_divisor": divisor})
        }
    )
    assert _daily_hours(ccnl, _request(), _DAY) == Decimal(6)


def test_daily_hours_before_divisor_starts_is_unknown() -> None:
    """Before the first dated divisor there is no fallback."""
    ccnl = load_ccnl("commercio-confcommercio")
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(156)
            ),
        )
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"hourly_divisor": divisor})
        }
    )
    assert _daily_hours(ccnl, _request(), _DAY) is None


def test_elastic_allowance_is_added_to_each_level() -> None:
    """The annual 120 euro allowance pays 10 per month."""
    ccnl = load_ccnl("turismo-federalberghi")
    request = replace(
        _request(),
        ccnl_id="turismo-federalberghi",
        elastic_clause_allowance=Decimal(120),
    )
    result = with_pay_elements(ccnl, request, _DAY, (), None)
    line = next(
        a for a in result.ccnl.levels[0].fixed_allowances if a.code == ALLOWANCE_CODE
    )
    assert line.monthly.value_at(_DAY) == Decimal(10)


def test_unstated_option_reports_the_requested_level() -> None:
    """The default integrative choice leaves both level elements open."""
    slug = "autoferrotranvieri-internavigatori"
    request = replace(_request(), ccnl_id=slug, level_code="100")
    result = with_pay_elements(load_ccnl(slug), request, _DAY, (), None)
    assert result.option_unstated == (
        (INTEGRATIVE, "TRATT_INTEGRATIVO"),
        (INTEGRATIVE, "TRATT_INTEGRATIVO_50"),
    )


def test_extended_seasonal_term_accrues_in_twenty_sixths() -> None:
    """A seasonal term extended for its rest uses the special ratei rule."""
    slug = "pubblici-esercizi-fipe-angem"
    request = replace(
        _request(),
        ccnl_id=slug,
        contract_type=FixedTerm(
            renewals=0,
            naspi_exclusion=NaspiExclusion.SEASONAL,
            term_ends_on=date(2026, 2, 28),
        ),
        employment_period=EmploymentPeriod(date(2025, 6, 1), date(2026, 3, 3)),
        employer=EmployerProfile(
            headcount=Headcount(10), options={"seasonal_business": "seasonal"}
        ),
    )
    result = with_pay_elements(load_ccnl(slug), request, _DAY, (), None)
    rule = result.ccnl.parameters.accrual_rule
    assert rule is not None
    assert rule.comparison is AccrualComparison.WORKING_DAYS_26_OR_CUMULATED


def test_piecework_average_is_rejected_without_a_piecework_rule() -> None:
    """A positive average cannot be stated for a CCNL without piecework."""
    request = replace(_request(), piecework_hourly_average=Decimal(1))
    with pytest.raises(InvalidInputError) as caught:
        with_pay_elements(load_ccnl("commercio-confcommercio"), request, _DAY, (), None)
    assert caught.value.field == "PeriodFacts.piecework_hourly_average"


def test_level_specific_employer_rate_is_applied() -> None:
    """A rate for level 4 adds the employer night band at three euros."""
    rate = SecondLevelRate(
        work=SupplementWork.NIGHT,
        rate=Decimal(3),
        unit=RateUnit.PER_HOUR,
        agreement=SecondLevelAgreement.COMPANY,
        valid_from=date(2026, 1, 1),
        levels=("4",),
    )
    request = replace(
        _request(),
        employer=EmployerProfile(headcount=Headcount(10), second_level_rates=(rate,)),
    )
    result = with_pay_elements(
        load_ccnl("commercio-confcommercio"), request, _DAY, (), None
    )
    assert result.ccnl.work_rules is not None
    supplements = result.ccnl.work_rules.time_supplements
    assert supplements is not None
    band = next(b for b in supplements.supplement_bands if b.code == "EMPLOYER_NIGHT")
    assert band.rate.value_at(_DAY) == Decimal(3)


def test_individual_absorption_uses_requested_level() -> None:
    """The level 4 minimum rose 35, leaving 65 of a 100 euro element."""
    element = IndividualElement(
        "merit", Decimal(100), absorbable=True, as_of=date(2025, 3, 1)
    )
    request = replace(_request(), individual_elements=(element,))
    result = with_pay_elements(
        load_ccnl("commercio-confcommercio"), request, _DAY, (), None
    )
    line = next(
        a for a in result.ccnl.level_by_code("4").fixed_allowances if a.code == "merit"
    )
    assert line.monthly.value_at(_DAY) == Decimal(65)


def test_individual_absorption_includes_seniority_step() -> None:
    """A 20.66 step absorbs the merit allowance after its grant."""
    day = date(2026, 12, 1)
    ccnl = load_ccnl("commercio-confcommercio")
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "absorb_seniority_steps": True,
                    "minimum_not_absorbed_from": date(2026, 11, 1),
                }
            )
        }
    )
    element = IndividualElement(
        "merit", Decimal(100), absorbable=True, as_of=date(2026, 6, 1)
    )
    request = replace(
        _request(),
        individual_elements=(element,),
        seniority=SeniorityFact.since(
            date(2023, 10, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    result = with_pay_elements(ccnl, request, day, (), None)
    line = next(
        a for a in result.ccnl.level_by_code("4").fixed_allowances if a.code == "merit"
    )
    assert line.monthly.value_at(day) == Decimal("79.34")


def test_custodian_role_uses_worker_category() -> None:
    """The operaio custodian earns 90% of level 1 at 208 hours."""
    slug = "edilizia-artigianato-cna"
    request = replace(
        _request(), ccnl_id=slug, level_code="2", roles=frozenset({"custode"})
    )
    result = with_pay_elements(
        load_ccnl(slug), request, _DAY, (), WorkerCategory.OPERAIO
    )
    amount = result.ccnl.level_by_code("2").base_salary.value_at(_DAY)
    assert amount.quantize(Decimal(".01")) == (
        Decimal("1097.30") * Decimal(".90") * 208 / 173
    ).quantize(Decimal(".01"))


def test_omitted_category_fund_adds_its_element() -> None:
    """An omitted fund covering operai pays its 16 euro alternative."""
    ccnl = load_ccnl("commercio-confcommercio")
    fund = next(f for f in ccnl.parameters.health_funds if f.code == "fondo_est")
    fund = fund.model_copy(update={"categories": frozenset({WorkerCategory.OPERAIO})})
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"health_funds": (fund,)})
        }
    )
    request = replace(
        _request(),
        work_province="IT-MI",
        employer=EmployerProfile(
            headcount=Headcount(10), contractual_funds=frozenset()
        ),
    )
    result = with_pay_elements(ccnl, request, _DAY, (), WorkerCategory.OPERAIO)
    line = next(
        a
        for a in result.ccnl.level_by_code("4").fixed_allowances
        if a.code == "fondo_est_element"
    )
    assert line.monthly.value_at(_DAY) == Decimal(16)


def test_hourly_permit_reduces_territorial_allowance_by_half_day() -> None:
    """Three hours of a six-hour day deduct half of 1/26 from 26 euros."""
    territorial = table(
        element(
            "local", "monthly_allowance", value=series("26"), absence_day_divisor=26
        )
    )
    request = replace(
        _request(),
        ccnl_id="edilizia-ance",
        level_code="1",
        work_province="IT-MO",
        weekly_hours=WeeklyHours(Decimal(36)),
        events=(LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.ROL, Decimal(3)),),
    )
    result = with_pay_elements(
        load_ccnl("edilizia-ance"),
        request,
        _DAY,
        (territorial,),
        WorkerCategory.OPERAIO,
    )
    line = next(
        a for a in result.ccnl.level_by_code("1").fixed_allowances if a.code == "local"
    )
    assert line.monthly.value_at(_DAY) == Decimal("25.50")


def test_territorial_unpriced_reports_the_workers_level() -> None:
    """An unknown value for level 1 is reported, not silently omitted."""
    gap = {
        "periods": [
            {"valid_from": "2026-01-01", "valid_until": None, "gap_kind": "unknown"}
        ]
    }
    territorial = table(
        element("local", "monthly_allowance", amount_by_level={"1": gap})
    )
    request = replace(
        _request(), ccnl_id="edilizia-ance", level_code="1", work_province="IT-MO"
    )
    result = with_pay_elements(
        load_ccnl("edilizia-ance"),
        request,
        _DAY,
        (territorial,),
        WorkerCategory.OPERAIO,
    )
    assert result.territorial_unpriced == ("local",)
