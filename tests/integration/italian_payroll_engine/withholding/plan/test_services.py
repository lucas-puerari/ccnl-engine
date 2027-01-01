"""Unit tests for the withholding plan used by a period calculation."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import EarningsYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.withholding.builders import (
    paid_before,
)

if TYPE_CHECKING:
    from italian_payroll_engine.calendar.payment.models import PaymentId

_YEAR = 2026
_COOP_SOCIALI = "cooperative-sociali"


def _paid(payments: tuple[PaymentId, ...]) -> PeriodState:
    """Return the state after ``payments`` of 2026, with no amount.

    Returns:
        A state whose accrual and cash parts close ``payments``.
    """
    return PeriodState(
        accrual=EmploymentAccrualState(
            competence_runs=tuple(p.run_id for p in payments)
        ),
        cash=TaxCashState(tax_year=_YEAR, payments=payments),
    )


def test_standalone_december_is_not_the_last_slot_with_half_fourteenth() -> None:
    """Without a schedule, December regular still leaves the tredicesima slot.

    With the twelve earlier payments identified, December is not the
    conguaglio: it withholds the tax of its own pay period (art. 23 c. 2
    lett. a) DPR 600/1973), not the balance of the year, which the
    tredicesima settles.
    """
    paid = _paid(paid_before(PayrollRun.regular(_YEAR, 12), Decimal("13.5")))
    opening = replace(
        paid,
        cash=replace(paid.cash, earnings=EarningsYtd(taxable=Decimal("18043.97"))),
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=_YEAR, month=12),
            payment_date=date(_YEAR, 12, 28),
            ccnl_id=_COOP_SOCIALI,
            level_code="D2",
            opening_state=opening,
            run=PayrollRun.regular(_YEAR, 12),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    tax = result.tax_computation
    assert tax.withholding_due > 0
    assert 0 < tax.ordinary_tax < tax.withholding_due
