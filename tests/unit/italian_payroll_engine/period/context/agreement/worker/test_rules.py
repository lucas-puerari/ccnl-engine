"""The worker's pay clauses receive the facts of the period."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import ContributableHours, FixedTerm, WorkerCategory
from italian_payroll_engine.leave.permit.models import PermitHours
from italian_payroll_engine.period.context.agreement.worker.rules import with_worker_pay
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_MONTH = date(2026, 3, 1)


def _request(ccnl: str, roles: frozenset[str]) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl,
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
        roles=roles,
        employment_period=EmploymentPeriod(date(2025, 5, 1)),
    )


def test_home_worker_role_removes_indirect_pay() -> None:
    """The home-work clause replaces the thirteenth with a percentage."""
    slug = "comunicazione-artigianato-confartigianato"
    request = _request(slug, frozenset({"lavorante_a_domicilio"}))
    result = with_worker_pay(load_ccnl(slug), request, None)
    assert result.parameters.additional_months.value_at(_MONTH) == 12
    assert result.parameters.seniority_increments.maximum_count == 0


def test_extra_service_at_a_covered_level_includes_the_extra_months() -> None:
    """FIPE art. 164: the level 4 extra's hourly rate already pays both months."""
    slug = "pubblici-esercizi-fipe-angem"
    request = replace(
        _request(slug, frozenset({"extra"})),
        ordinary_hours_worked=ContributableHours(Decimal(4), (Decimal(4),)),
    )

    result = with_worker_pay(load_ccnl(slug), request, None)

    assert result.parameters.additional_months.value_at(_MONTH) == Decimal(12)


def test_fixed_term_farm_worker_gets_the_terzo_elemento() -> None:
    """Operai agricoli art. 50 sets the fixed-term worker's supplement at 30.44%."""
    slug = "operai-agricoli-florovivaisti"
    request = replace(
        _request(slug, frozenset()),
        level_code="Area2",
        contract_type=FixedTerm(),
        category=WorkerCategory.OPERAIO,
    )

    result = with_worker_pay(load_ccnl(slug), request, request.category)

    hourly = result.parameters.hourly_pay
    assert hourly is not None
    assert {p.code: p.rate.value_at(_MONTH) for p in hourly.percentages}[
        "TERZO_ELEMENTO"
    ] == Decimal("0.3044")


def test_intermittent_permits_use_hire_seniority() -> None:
    """Ten completed months give 32 permit hours, divided by 12 x 170."""
    slug = "studi-professionali-confprofessioni"
    request = _request(slug, frozenset({"lavoro_intermittente"}))
    result = with_worker_pay(load_ccnl(slug), request, None)
    hourly = result.parameters.hourly_pay
    assert hourly is not None
    permits = next(p for p in hourly.percentages if p.code == "PERMESSI")
    assert permits.rate.value_at(_MONTH) == (Decimal(32) / 2040).quantize(
        Decimal("0.000001")
    )


def test_intermittent_permits_use_employer_headcount() -> None:
    """A firm above nine employees gives 68 annual hours, over 12 x 170."""
    slug = "studi-professionali-confprofessioni"
    ccnl = load_ccnl(slug)
    work = ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    leave = work.leave_rules
    permit = leave.permits[0].model_copy(
        update={
            "ramp": None,
            "annual_hours": (
                PermitHours(hours=Decimal(40)),
                PermitHours(hours=Decimal(68), headcount_above=9),
            ),
            "extra_hours": (),
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={"leave_rules": leave.model_copy(update={"permits": (permit,)})}
            )
        }
    )
    request = _request(slug, frozenset({"lavoro_intermittente"}))
    result = with_worker_pay(ccnl, request, None)
    hourly = result.parameters.hourly_pay
    assert hourly is not None
    permits = next(p for p in hourly.percentages if p.code == "PERMESSI")
    assert permits.rate.value_at(_MONTH) == (Decimal(68) / 2040).quantize(
        Decimal("0.000001")
    )
