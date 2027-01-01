"""What a run with absences taxes at 5%: Turismo Federalberghi, level 4.

The minimo of July 2026 is 1,695.69 and 145.00 of it is the renewal of 5 July
2024 (1,550.69 before it).  A day is 1/26 of the pay.
"""

from __future__ import annotations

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
            employment_period=EmploymentPeriod(_HIRED, ended),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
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
