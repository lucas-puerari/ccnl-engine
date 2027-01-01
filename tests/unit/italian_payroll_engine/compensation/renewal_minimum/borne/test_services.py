"""What a run with absences taxes at 5%: Turismo Federalberghi, level 4.

The minimo of July 2026 is 1,695.69 and 145.00 of it is the renewal of 5 July
2024 (1,550.69 before it).  A day is 1/26 of the pay.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    PayrollRun,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.renewal_minimum.borne.services import (
    assessed,
    borne_by_employer,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
    CompetencePeriod,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

_D = Decimal
_HIRED = date(2025, 1, 1)
_INCOME = _D(30000)


def _deducted(item_id: str) -> AbsenceDeduction:
    return AbsenceDeduction(
        item_id=item_id,
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 28),
        quantity=_D(1),
        amount=_D("169.57"),
        absence_days=_D(0),
    )


def _taxed(
    run: PayrollRun,
    item_id: str = "x",
    *,
    ended: date | None = None,
    income: Decimal = _INCOME,
    hired: date = _HIRED,
) -> Decimal:
    """Return what a run taxes with a tenth of its 1,695.69 deducted.

    Returns:
        The increment inside the pay the employer bears.
    """
    ctx = build_context(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=run.month),
            run=run,
            payment_date=date(2026, run.month, 28),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(hired, ended),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            sector=EmploymentSector.PRIVATE,
            opening_state=PeriodState.zero(),
            prior_year=PriorYearTaxFacts(employment_income=income),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    assert ctx.renewal is not None
    return borne_by_employer(ctx, ctx.renewal, (_deducted(item_id),))


def test_the_ratei_an_insurer_paid_belong_to_the_extra_month() -> None:
    """They take a tenth of the 14th, and of the 13th, not of July."""
    ratei = "insurer_ratei_x"
    assert _taxed(PayrollRun.fourteenth(2026, 6), ratei) == _D("130.50")
    assert _taxed(PayrollRun.thirteenth(2026, 12), ratei) == _D("130.50")
    assert _taxed(PayrollRun.regular(2026, 7), ratei) == _D("145.00")


def test_the_ferie_an_insurer_paid_belong_to_the_month_they_are_taken() -> None:
    """They take a tenth of July, nothing at the end of the employment."""
    july, ferie = PayrollRun.regular(2026, 7), "insurer_ferie_x"
    assert _taxed(july) == _D("130.50")
    assert _taxed(july, ferie) == _D("130.50")
    assert _taxed(july, ferie, ended=date(2026, 7, 31)) == _D("145.00")


def test_a_worker_out_of_the_tax_regime_has_no_taxed_increment() -> None:
    """Prior-year employment income above 33,000 precludes the 5% tax."""
    july = PayrollRun.regular(2026, 7)
    assert _taxed(july, income=_D(32999)) == _D("130.50")
    assert _taxed(july, income=_D(33000)) == _D("130.50")
    assert _taxed(july, income=_D(33001)) == 0


def test_seniority_counts_in_the_pay_an_absence_reduces() -> None:
    """Three years earn one level 4 scatto of 33.05 (Turismo art. 158)."""
    pay = _D("1695.69") + _D("33.05")
    expected = (_D(145) * (pay - _D("169.57")) / pay).quantize(_D("0.01"))
    assert _taxed(PayrollRun.regular(2026, 7), hired=date(2023, 1, 1)) == expected


def test_only_an_hourly_top_up_creates_an_assessment_without_hours() -> None:
    """Edilizia CNA level 1: spread the 110 rise across all the absence pay.

    The July minimum is 1,097.30 versus 987.30 before the renewal. The base
    for the absence also includes 512.58 contingenza and 10.33 EDR, so the
    employer's 109.73 carries 110 x 109.73 / 1,620.21.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 7),
        payment_date=date(2026, 7, 28),
        ccnl_id="edilizia-artigianato-cna",
        level_code="1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(_HIRED),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        sector=EmploymentSector.PRIVATE,
        ordinary_hours_worked=ContributableHours(_D(0)),
        prior_year=PriorYearTaxFacts(employment_income=_INCOME),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    top_up = AbsenceIntegrationItem(
        item_id="employer_top_up",
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 28),
        quantity=_D(1),
        amount=_D("109.73"),
        absence_days=_D(1),
    )

    assert assessed(ctx, ()) is None
    assert assessed(ctx, (_deducted("unpaid"),)) is None
    assessment = assessed(ctx, (top_up,))

    assert assessment is not None
    assert assessment.decision.reason_code == "renewal_increment_in_minimum_taxed"
    assert assessment.taxed_increment == 0
    expected = (_D(110) * _D("109.73") / _D("1620.21")).quantize(_D("0.01"))
    assert borne_by_employer(ctx, assessment, (top_up,)) == expected


def _edilizia_request() -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 7),
        payment_date=date(2026, 7, 28),
        ccnl_id="edilizia-artigianato-cna",
        level_code="1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(_HIRED),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        sector=EmploymentSector.PRIVATE,
        prior_year=PriorYearTaxFacts(employment_income=_INCOME),
    )


def _employer_top_up() -> AbsenceIntegrationItem:
    return AbsenceIntegrationItem(
        item_id="employer_top_up",
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 28),
        quantity=_D(1),
        amount=_D(10),
        absence_days=_D(1),
    )


def test_hourly_deduction_reduces_the_worked_increment_not_the_top_up() -> None:
    """Deduct from the increment on 17.3 of 173 hours; add the top-up separately."""
    month_pay = _D("1097.30") + _D("512.58") + _D("10.33")
    worked_pay = (month_pay / 10).quantize(_D("0.01"))
    deduction = _deducted("insurer_ferie_x").model_copy(update={"amount": _D("16.20")})
    top_up = _employer_top_up()
    kept = (_D(11) * (worked_pay - deduction.amount) / worked_pay).quantize(_D("0.01"))
    added = (_D(110) * top_up.amount / month_pay).quantize(_D("0.01"))
    request = replace(
        _edilizia_request(), ordinary_hours_worked=ContributableHours(_D("17.3"))
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assessment = ctx.renewal

    assert assessment is not None
    assert borne_by_employer(ctx, assessment, (deduction, top_up)) == kept + added


def test_a_monthly_paid_adjustment_top_up_does_not_create_an_assessment() -> None:
    """An adjustment posts no minimum, and only hourly top-ups create a regime."""
    request = replace(
        _edilizia_request(),
        run=PayrollRun.adjustment(2026, 7),
        category=WorkerCategory.IMPIEGATO,
        level_code="4",
        ordinary_hours_worked=None,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert assessed(ctx, (_employer_top_up(),)) is None
