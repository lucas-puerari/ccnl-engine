"""Termination must not lose the reduction of the final paid month."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId


def test_half_paid_month_lowers_last_rateo() -> None:
    """Six earned twelfths less half of June's twelfth = 5.5 twelfths."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=6),
        payment_date=date(2026, 6, 27),
        ccnl_id="istruzione-ricerca-aran",
        level_code="ASSISTENTE",
        run=PayrollRun.regular(2026, 6),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 6, 30), TerminationCause.RESIGNATION, False
        ),
        events=(
            AbsenceEvent(
                date(2026, 6, 1),
                hours=Decimal(160),
                end_date=date(2026, 6, 30),
                reason="criminal_case_suspension",
                suspends_accrual=False,
            ),
        ),
    )
    accruals = run_settlements(request, load_ccnl("istruzione-ricerca-aran"))
    (thirteenth,) = (a for a in accruals if a.kind is ExtraMonthKind.THIRTEENTH)
    assert (thirteenth.fraction * 12).quantize(Decimal("0.01")) == Decimal("5.50")
