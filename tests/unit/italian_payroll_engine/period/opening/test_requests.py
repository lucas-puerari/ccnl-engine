"""Tax-year validation of opening states."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.opening.requests import validate_tax_year
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.run.types import PeriodId, RunKind
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.schedule.models import (
    WithholdingSchedule,
    WithholdingSlot,
)


def test_other_opening_year_reports_tax_year_feature_and_guidance() -> None:
    """An opening from another tax year identifies the feature and remedy."""
    opening = PeriodState(cash=TaxCashState(tax_year=2025))
    expected = (
        "run 2026-06 paid on 2026-06-27 belongs to tax year 2026 "
        "(TUIR art. 51 c. 1), but opening_state is for tax year "
        "2025: open the new tax year with close_tax_year() "
        "on the closing state of the last run of the previous year"
    )

    with pytest.raises(InvalidInputError) as error:
        validate_tax_year(PeriodId(2026, 6), date(2026, 6, 27), opening, None)

    assert error.value.feature == "tax_year"
    assert str(error.value) == expected


def test_schedule_in_another_year_reports_tax_year_feature() -> None:
    """A schedule must belong to the payment's tax year."""
    payment = PaymentId(PayrollRunId(2025, 6, RunKind.REGULAR), date(2025, 6, 27))
    schedule = WithholdingSchedule(2025, (WithholdingSlot(payment),))
    with pytest.raises(InvalidInputError) as error:
        validate_tax_year(PeriodId(2026, 6), date(2026, 6, 27), PeriodState(), schedule)
    assert error.value.feature == "tax_year"


def test_future_obligation_reports_tax_year_feature_and_origin() -> None:
    """An unbound opening cannot carry an obligation from a future year."""
    plan = RecoveryPlan(
        kind="trattamento_integrativo",
        original_amount=Decimal(80),
        installment_amount=Decimal(10),
        installments_total=8,
        installments_posted=0,
    )
    obligation = RecoveryObligation(tax_year=2027, plan=plan)
    opening = PeriodState(
        cash=TaxCashState(obligations=EmploymentObligations(recoveries=(obligation,)))
    )
    expected = (
        "opening_state carries an obligation opened in 2027, after "
        "the tax year of the run (2026)"
    )

    with pytest.raises(InvalidInputError) as error:
        validate_tax_year(PeriodId(2026, 6), date(2026, 6, 27), opening, None)

    assert error.value.feature == "tax_year"
    assert str(error.value) == expected
