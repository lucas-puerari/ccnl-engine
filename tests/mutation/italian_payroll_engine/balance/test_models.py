"""Tests for structured errors from the combined period state."""

from datetime import date

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId

_JANUARY = PayrollRunId.parse("2026-01-regular")


def test_unclosed_payment_reports_field_and_feature() -> None:
    """An unclosed payment is rejected with its structured context."""
    payment = PaymentId(_JANUARY, date(2026, 1, 27))
    cash = TaxCashState(tax_year=2026, payments=(payment,))

    with pytest.raises(InvalidInputError) as error:
        PeriodState(cash=cash)

    assert error.value.field == "PeriodState.cash.payments"
    assert error.value.feature == "period_state"
    assert str(error.value) == (
        f"payment '{payment}' settles run '{_JANUARY}', "
        "which the accrual state has not closed"
    )


@pytest.mark.parametrize(
    ("runs", "expected"),
    [
        ("2026-01-regular", "must be a tuple of PayrollRunId"),
        (("2026-01-regular",), "must hold PayrollRunId only"),
    ],
)
def test_invalid_uncomputed_runs_report_field_and_feature(
    runs: object, expected: str
) -> None:
    """Both invalid collection and invalid element report their context."""
    with pytest.raises(InvalidInputError) as error:
        PeriodState(uncomputed_runs=runs)  # type: ignore[arg-type]

    assert error.value.field == "PeriodState.uncomputed_runs"
    assert error.value.feature == "period_state"
    assert str(error.value) == f"PeriodState.uncomputed_runs {expected}, got {runs!r}"


def test_closed_uncomputed_run_reports_field_and_feature() -> None:
    """A single conflicting run is rejected with its structured context."""
    accrual = EmploymentAccrualState(competence_runs=(_JANUARY,))

    with pytest.raises(InvalidInputError) as error:
        PeriodState(accrual=accrual, uncomputed_runs=(_JANUARY,))

    assert error.value.field == "PeriodState.uncomputed_runs"
    assert error.value.feature == "period_state"
    assert str(error.value) == (
        "run '2026-01-regular' is both closed and uncomputed: a run left "
        "out of a year has no balances to close"
    )
