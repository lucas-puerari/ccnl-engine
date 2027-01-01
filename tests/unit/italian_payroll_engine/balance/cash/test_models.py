"""Tests for the tax cash state: payments of one tax year, no maximum."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import EarningsYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_PAYMENTS = "TaxCashState.payments"


def _paid(text: str, paid_on: date) -> PaymentId:
    return PaymentId(PayrollRunId.parse(text), paid_on)


def _tax_year_2027() -> tuple[PaymentId, ...]:
    """Return December 2026 paid on 13 January 2027, then the 2027 payslips.

    Returns:
        Fifteen payments of tax year 2027: one late regular of 2026, twelve
        regular months, the quattordicesima and the tredicesima.
    """
    payments = [_paid("2026-12-regular", date(2027, 1, 13))]
    for month in range(1, 13):
        payments.append(_paid(f"2027-{month:02d}-regular", date(2027, month, 27)))
        if month == 6:
            payments.append(_paid("2027-06-fourteenth", date(2027, 6, 27)))
    payments.append(_paid("2027-12-thirteenth", date(2027, 12, 27)))
    return tuple(payments)


class TestPayments:
    """Payments closed in the tax year."""

    def test_holds_more_than_fourteen_payments(self) -> None:
        """Fifteen payments of two competence years fit in one tax year."""
        payments = _tax_year_2027()
        state = TaxCashState(tax_year=2027, payments=payments, conguaglio=payments[-1])

        assert state.is_complete
        assert state.withholding_payments_closed == 15
        assert state.prior_competence_payments == payments[:1]

    def test_rejects_a_run_paid_twice(self) -> None:
        """A run is paid once, whatever the payment date."""
        with pytest.raises(InvalidInputError, match="already paid") as info:
            TaxCashState(
                tax_year=2026,
                payments=(
                    _paid("2026-01-regular", date(2026, 1, 27)),
                    _paid("2026-01-regular", date(2026, 1, 28)),
                ),
            )

        assert info.value.field == _PAYMENTS

    def test_rejects_a_payment_of_another_tax_year(self) -> None:
        """December 2026 paid on 13 January 2027 is not a 2026 payment."""
        with pytest.raises(InvalidInputError, match="belongs to tax year 2027") as info:
            TaxCashState(
                tax_year=2026,
                payments=(_paid("2026-12-regular", date(2027, 1, 13)),),
            )
        assert info.value.feature == "tax_cash_state"

    def test_rejects_payments_without_a_tax_year(self) -> None:
        """Payments belong to a tax year."""
        with pytest.raises(InvalidInputError, match="requires a tax_year"):
            TaxCashState(
                payments=(_paid("2026-01-regular", date(2026, 1, 27)),),
            )

    def test_rejects_a_payment_dated_before_the_last_one(self) -> None:
        """Payments close in payment order: each reads the totals before it."""
        with pytest.raises(InvalidInputError, match="dated before") as info:
            TaxCashState(
                tax_year=2026,
                payments=(
                    _paid("2026-12-thirteenth", date(2026, 12, 15)),
                    _paid("2026-11-regular", date(2026, 11, 27)),
                ),
            )

        assert info.value.field == _PAYMENTS

    def test_an_adjustment_takes_no_slot(self) -> None:
        """An adjustment payment does not count against the counter."""
        state = TaxCashState(
            tax_year=2026,
            payments=(_paid("2026-01-adjustment", date(2026, 2, 27)),),
        )

        assert state.withholding_payments_closed == 0

    def test_check_next_payment(self) -> None:
        """The rules apply to the next payment before it is computed."""
        state = TaxCashState(
            tax_year=2026,
            payments=(_paid("2026-03-regular", date(2026, 3, 27)),),
        )

        state.check_next_payment(_paid("2026-04-regular", date(2026, 4, 27)))
        with pytest.raises(InvalidInputError, match="already paid"):
            state.check_next_payment(_paid("2026-03-regular", date(2026, 3, 28)))

    def test_unbound_state_accepts_a_payment_of_any_year(self) -> None:
        """Without a tax year only a repeated run is rejected."""
        TaxCashState().check_next_payment(_paid("2030-01-regular", date(2030, 1, 27)))


class TestConguaglio:
    """The year is complete when its last slot payment settled the conguaglio."""

    _NOVEMBER = _paid("2026-11-regular", date(2026, 11, 27))
    _THIRTEENTH = _paid("2026-12-thirteenth", date(2026, 12, 15))

    def test_incomplete_without_a_conguaglio(self) -> None:
        """Payments alone do not complete the year."""
        state = TaxCashState(tax_year=2026, payments=(self._THIRTEENTH,))

        assert not state.is_complete

    def test_complete_on_the_conguaglio(self) -> None:
        """The tredicesima paid last settled the year."""
        state = TaxCashState(
            tax_year=2026,
            payments=(self._NOVEMBER, self._THIRTEENTH),
            conguaglio=self._THIRTEENTH,
        )

        assert state.is_complete

    @pytest.mark.parametrize(
        "payments", [(), (_THIRTEENTH, _paid("2026-12-regular", date(2026, 12, 20)))]
    )
    def test_rejects_a_conguaglio_that_is_not_the_last_slot_payment(
        self, payments: tuple[PaymentId, ...]
    ) -> None:
        """The conguaglio is the last payment that takes a slot."""
        with pytest.raises(InvalidInputError, match="last payment") as info:
            TaxCashState(tax_year=2026, payments=payments, conguaglio=self._THIRTEENTH)

        assert info.value.field == "TaxCashState.conguaglio"

    def test_an_adjustment_after_the_conguaglio_keeps_it(self) -> None:
        """An adjustment takes no slot: the conguaglio stays the last one."""
        adjustment = _paid("2026-12-adjustment", date(2026, 12, 30))
        state = TaxCashState(
            tax_year=2026,
            payments=(self._THIRTEENTH, adjustment),
            conguaglio=self._THIRTEENTH,
        )

        assert state.paid_runs == {self._THIRTEENTH.run_id, adjustment.run_id}

    @pytest.mark.parametrize(
        ("kwargs", "field"),
        [
            ({"conguaglio": "2026-12-regular"}, "TaxCashState.conguaglio"),
            ({"tax_year": 2019}, "TaxCashState.tax_year"),
            ({"tax_year": 10000}, "TaxCashState.tax_year"),
            *[
                ({name: value}, f"TaxCashState.{name}")
                for name in (
                    "earnings",
                    "fringe",
                    "tax",
                    "trattamento",
                    "somma_esente",
                    "ulteriore_detrazione",
                    "work_time_regime",
                    "shortfall",
                    "obligations",
                )
                for value in (None, "invalid")
            ],
            ({"payments": "2026-01-regular@2026-01-27"}, _PAYMENTS),
            ({"payments": ["invalid"]}, "TaxCashState.payments[0]"),
        ],
    )
    def test_rejects_invalid_fields(
        self, kwargs: dict[str, object], field: str
    ) -> None:
        """Each field is checked for its type and range."""
        with pytest.raises(InvalidInputError) as info:
            TaxCashState(**kwargs)  # type: ignore[arg-type]

        assert info.value.field == field
        assert info.value.feature == "tax_cash_state"

    def test_rejects_spell_from_another_year(self) -> None:
        """The error identifies the employment spells field."""
        spell = EmploymentSpell(date(2027, 1, 1), date(2027, 1, 31), False)
        with pytest.raises(InvalidInputError) as info:
            TaxCashState(tax_year=2026, employment_spells=(spell,))
        assert info.value.field == "TaxCashState.employment_spells"

    def test_normalizes_payment_and_spell_lists(self) -> None:
        """Lists of valid payments and spells become immutable tuples."""
        payment = _paid("2026-01-regular", date(2026, 1, 27))
        spell = EmploymentSpell(date(2026, 1, 1), date(2026, 1, 31), False)
        state = TaxCashState(
            tax_year=2026,
            payments=[payment],  # type: ignore[arg-type]
            employment_spells=[spell],  # type: ignore[arg-type]
        )

        assert state.payments == (payment,)
        assert state.employment_spells == (spell,)

    def test_keeps_the_ytd_accounts(self) -> None:
        """The accounts are stored as given."""
        state = TaxCashState(earnings=EarningsYtd(taxable=Decimal("100.00")))

        assert state.earnings.taxable == Decimal("100.00")


class TestObligations:
    """Obligations carried into the tax year."""

    @staticmethod
    def _obligations(tax_year: int) -> EmploymentObligations:
        plan = RecoveryPlan(
            kind="trattamento_integrativo",
            original_amount=Decimal(80),
            installment_amount=Decimal(10),
            installments_total=8,
            installments_posted=0,
        )
        return EmploymentObligations(
            recoveries=(RecoveryObligation(tax_year=tax_year, plan=plan),)
        )

    def test_rejects_a_recovery_opened_after_its_tax_year(self) -> None:
        """A 2027 recovery cannot sit in a 2026 state."""
        with pytest.raises(InvalidInputError, match="opened in 2027") as info:
            TaxCashState(tax_year=2026, obligations=self._obligations(2027))

        assert info.value.field == "TaxCashState.obligations"

    def test_unbound_state_accepts_any_recovery(self) -> None:
        """Without a tax year there is nothing to compare the origin with."""
        state = TaxCashState(obligations=self._obligations(2027))

        assert state.obligations.latest_tax_year == 2027


_JANUARY = PaymentId.parse("2026-01-regular@2026-01-27")
_FEBRUARY = PaymentId.parse("2026-02-regular@2026-02-27")
_MARCH = PaymentId.parse("2026-03-regular@2026-03-27")
_APRIL_EARLY = PaymentId.parse("2026-04-regular@2026-04-01")
_CARRIED = EmploymentObligations(
    deferred_shortfall=(
        DeferredShortfall(2027, date(2027, 12, 1), date(2027, 12, 1), Decimal(10)),
    )
)


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(TaxCashState, payments=(_JANUARY,)),
            "TaxCashState.payments requires a tax_year",
            "TaxCashState.payments",
        ),
        (
            partial(TaxCashState, 2026, (_JANUARY, _FEBRUARY), _JANUARY),
            (
                "conguaglio '2026-01-regular@2026-01-27' must be the last payment "
                "of the tax year that takes a withholding slot"
            ),
            "TaxCashState.conguaglio",
        ),
        (
            partial(TaxCashState, 2026, obligations=_CARRIED),
            (
                "obligations include one opened in 2027, after the tax year of "
                "the state (2026)"
            ),
            "TaxCashState.obligations",
        ),
        (
            partial(TaxCashState, 2026, (_JANUARY, _JANUARY)),
            (
                "payment '2026-01-regular@2026-01-27': run '2026-01-regular' is "
                "already paid in this tax year; a retry of a payment must open "
                "with the state before it"
            ),
            "TaxCashState.payments",
        ),
        (
            partial(
                TaxCashState(2026, (_JANUARY, _FEBRUARY, _MARCH)).check_next_payment,
                PaymentId.parse("2026-01-thirteenth@2026-01-05"),
            ),
            (
                "payment '2026-01-thirteenth@2026-01-05' is dated before payment "
                "'2026-03-regular@2026-03-27', already closed: the payments of a "
                "tax year close in payment order, because each withholding reads "
                "the totals of the payments made before it"
            ),
            "TaxCashState.payments",
        ),
    ],
)
def test_an_impossible_cash_state_is_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the field and the payment or year that breaks it."""
    assert_refused(build, message, field, "tax_cash_state")


def test_the_obligations_and_conguaglio_of_the_year_are_kept() -> None:
    """The last slot payment settles, and an obligation may open in the year."""
    state = TaxCashState(2027, (), obligations=_CARRIED)
    settled = TaxCashState(2026, (_JANUARY, _APRIL_EARLY), _APRIL_EARLY)

    assert (state.obligations, settled.conguaglio) == (_CARRIED, _APRIL_EARLY)
