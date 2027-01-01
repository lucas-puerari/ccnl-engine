"""Tests for the state entering a run: accrual state and tax cash state."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId

_JANUARY = PayrollRunId.parse("2026-01-regular")
_PAID = PaymentId(_JANUARY, date(2026, 1, 27))


def _paid_january() -> PeriodState:
    return PeriodState(
        accrual=EmploymentAccrualState(competence_runs=(_JANUARY,)),
        cash=TaxCashState(tax_year=2026, payments=(_PAID,)),
    )


class TestPeriodState:
    """Composition and cross-checks of the two states."""

    def test_zero_closes_nothing(self) -> None:
        """A new employment has no run, no payment and no tax year."""
        state = PeriodState.zero()

        assert state.accrual.competence_runs == ()
        assert state.cash.payments == ()
        assert state.cash.withholding_payments_closed == 0
        assert state.tax_year is None

    def test_schema_version(self) -> None:
        """Schema 26 keeps the runs that settled the TFR and paid the notice."""
        assert PeriodState.SCHEMA_VERSION == 33

    def test_tax_year_is_that_of_the_cash_state(self) -> None:
        """The tax year is read from the cash state."""
        assert _paid_january().tax_year == 2026

    def test_history_is_known_unless_the_engine_marks_it(self) -> None:
        """A state the caller builds states its history; a flag is a bool."""
        assert PeriodState.zero().history_known
        with pytest.raises(InvalidInputError) as info:
            PeriodState(history_known=1)  # type: ignore[arg-type]

        assert info.value.field == "PeriodState.history_known"
        assert info.value.feature == "period_state"

    def test_rejects_a_payment_of_a_run_not_closed(self) -> None:
        """A payment settles a run the accrual state has closed."""
        with pytest.raises(InvalidInputError, match="has not closed") as info:
            PeriodState(cash=_paid_january().cash)

        assert info.value.field == "PeriodState.cash.payments"

    def test_accrual_may_hold_runs_of_earlier_tax_years(self) -> None:
        """The accrual state survives the change of tax year."""
        state = PeriodState(
            accrual=EmploymentAccrualState(competence_runs=(_JANUARY,)),
            cash=TaxCashState(tax_year=2027),
        )

        assert state.accrual.regular_months(2026) == 1

    @pytest.mark.parametrize(
        ("kwargs", "field"),
        [
            ({"accrual": ()}, "PeriodState.accrual"),
            ({"accrual": None}, "PeriodState.accrual"),
            ({"cash": None}, "PeriodState.cash"),
            ({"termination": None}, "PeriodState.termination"),
            ({"termination": ()}, "PeriodState.termination"),
        ],
    )
    def test_rejects_a_field_of_the_wrong_type(
        self, kwargs: dict[str, object], field: str
    ) -> None:
        """Each field is checked for its type."""
        with pytest.raises(InvalidInputError) as info:
            PeriodState(**kwargs)  # type: ignore[arg-type]

        assert info.value.field == field
        assert info.value.feature == "period_state"

    def test_uncomputed_runs_are_kept_once_in_run_order(self) -> None:
        """A list in any order, with repeats, becomes a tuple in run order."""
        march = PayrollRunId.parse("2026-03-regular")
        thirteenth = PayrollRunId.parse("2026-12-thirteenth")

        state = PeriodState(
            uncomputed_runs=[thirteenth, march, thirteenth]  # type: ignore[arg-type]
        )

        assert state.uncomputed_runs == (march, thirteenth)
        assert PeriodState.zero().uncomputed_runs == ()

    @pytest.mark.parametrize(
        ("runs", "match"),
        [
            ("2026-03-regular", "a tuple of PayrollRunId"),
            ({_JANUARY}, "a tuple of PayrollRunId"),
            (("2026-03-regular",), "PayrollRunId only"),
        ],
    )
    def test_rejects_uncomputed_runs_that_are_not_run_ids(
        self, runs: object, match: str
    ) -> None:
        """The runs are PayrollRunId in a tuple or a list."""
        with pytest.raises(InvalidInputError, match=match) as info:
            PeriodState(uncomputed_runs=runs)  # type: ignore[arg-type]

        assert info.value.field == "PeriodState.uncomputed_runs"

    def test_rejects_a_run_both_closed_and_uncomputed(self) -> None:
        """A run left out of a year has no balances to close."""
        with pytest.raises(
            InvalidInputError, match="run '2026-01-regular' is both closed"
        ) as info:
            PeriodState(
                accrual=EmploymentAccrualState(competence_runs=(_JANUARY,)),
                uncomputed_runs=(_JANUARY,),
            )

        assert info.value.field == "PeriodState.uncomputed_runs"

    def test_check_next_rejects_a_retry_of_the_same_payment(self) -> None:
        """A state that closed the payment rejects it: no double count."""
        state = _paid_january()

        with pytest.raises(InvalidInputError, match="already closed"):
            state.check_next(_PAID)

    def test_check_next_rejects_a_payment_of_another_tax_year(self) -> None:
        """The run may close, but its payment belongs to 2027."""
        state = _paid_january()
        late = PaymentId(PayrollRunId.parse("2026-12-regular"), date(2027, 1, 13))

        with pytest.raises(InvalidInputError, match="belongs to tax year 2027"):
            state.check_next(late)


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
    february = PayrollRunId.parse("2026-02-regular")
    accrual = EmploymentAccrualState(competence_runs=(_JANUARY, february))

    with pytest.raises(InvalidInputError) as error:
        PeriodState(accrual=accrual, uncomputed_runs=(february, _JANUARY))

    assert error.value.field == "PeriodState.uncomputed_runs"
    assert error.value.feature == "period_state"
    assert str(error.value) == (
        "run '2026-01-regular' is both closed and uncomputed: a run left "
        "out of a year has no balances to close"
    )
