"""Extra-month ratei in the year: run rateo, settlement at termination, absences."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import _standalone_accrual
from italian_payroll_engine.irpef.computation.services import compute_tax
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.builders import (
    make_year_rules,
)
from tests.unit.italian_payroll_engine.irpef.builders import (
    ANNUAL_TAX_FACTS,
    OPENING_TAX_CREDITS,
    ORDINARY_TAX_RUN,
    tax_withholding,
)


def test_employment_days_are_capped_at_365() -> None:
    """A leap year fully employed has 366 days; the deduction uses 365."""
    rules = make_year_rules()
    capped = compute_tax(
        Decimal(20_000),
        rules,
        facts=replace(ANNUAL_TAX_FACTS, eligible_work_days=366),
        withholding=tax_withholding(12),
        credit_state=OPENING_TAX_CREDITS,
        run=ORDINARY_TAX_RUN,
    ).computation
    full = compute_tax(
        Decimal(20_000),
        rules,
        facts=ANNUAL_TAX_FACTS,
        withholding=tax_withholding(12),
        credit_state=OPENING_TAX_CREDITS,
        run=ORDINARY_TAX_RUN,
    ).computation
    assert capped == full


@pytest.mark.parametrize(
    ("prior", "fraction"),
    [(None, "0.9722"), (Decimal("0.5"), "0.9306")],
    ids=["no_earlier_loss", "half_a_rateo_lost_before"],
)
def test_a_thirteenth_loses_the_days_paid_in_part(
    prior: Decimal | None, fraction: str
) -> None:
    """School art. 80 c. 6: June at half pay, 1 to 10 June already out.

    Twenty days of June at half are 20 x 0.5 / 30 = 1/3 of a rateo: 12 less
    1/3 over 12 is 0.9722, less half a rateo more 0.9306.  The first five days
    accrue no extra month, the next five no thirteenth.
    """
    june = tuple(date(2026, 6, day) for day in range(1, 11))
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        non_accruing_days=june[:5],
        kind_non_accruing_days=june[5:],
    )
    state = PeriodState.zero()
    accrued = replace(state.accrual, extra_month_windows=(window,))
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 27),
        ccnl_id="istruzione-ricerca-aran",
        level_code="ASSISTENTE",
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        opening_state=replace(state, accrual=accrued),
        thirteenth_reduced_ratei=prior,
        events=(
            AbsenceEvent(
                june[0],
                hours=Decimal(160),
                end_date=date(2026, 6, 30),
                reason="criminal_case_suspension",
                suspends_accrual=False,
            ),
        ),
    )

    accrual = _standalone_accrual(
        request,
        load_ccnl("istruzione-ricerca-aran"),
        date(2026, 12, 27),
        ExtraMonthKind.THIRTEENTH,
        PayrollRun.thirteenth(2026, 12),
    )

    assert accrual.fraction.quantize(Decimal("0.0001")) == Decimal(fraction)
