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
    borne_by_employer,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import AbsenceDeduction, CompetencePeriod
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
    run: PayrollRun, item_id: str = "x", *, ended: date | None = None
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
            prior_year=PriorYearTaxFacts(employment_income=_INCOME),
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
