"""An annual donation is not a cashable accrual or a debit of personal ferie."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.inputs import FerieDonation, LeaveTakenEvent
from italian_payroll_engine.leave.services import leave_terms
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.leave.usage.services import _check_donation, _taken
from tests.unit.italian_payroll_engine.working_time.category.builders import context

_DAY = date(2026, 3, 10)
_FERIE = LeaveBucket.FERIE
_HOSPITAL = "sanita-privata-aiop-aris"
_DONATION_ERROR = ("LeaveTakenEvent.donation", "leave")


def _event(days: str, donation: FerieDonation, day: int = 10) -> LeaveTakenEvent:
    """Return a March leave event charged to a caller-declared donation.

    Returns:
        The event.
    """
    return LeaveTakenEvent(
        _DAY.replace(day=day), _FERIE, Decimal(days), donation=donation
    )


def _take(
    *events: LeaveTakenEvent, ccnl: str = _HOSPITAL, level: str = "A1"
) -> Decimal:
    """Run the balance step with five days of personal leave.

    Returns:
        The personal residual; test events may include both kinds of leave.
    """
    ctx = context(ccnl, level, *events)
    balance = LeaveBalance(_FERIE, 2026, Decimal(60), Decimal(0))
    account, payment = _taken(ctx, LeaveAccount((balance,)), leave_terms(ctx))
    assert payment is None
    return account.balance(_FERIE, 2026).residual


@pytest.mark.parametrize("received", ["29.99", "30"])
def test_annual_cap_applies_to_receipts_not_just_this_period(received: str) -> None:
    """Two donated days do not spend the five personal days; an ordinary day does."""
    donation = FerieDonation(Decimal(received), Decimal("27.99"))
    own = LeaveTakenEvent(_DAY.replace(day=9), _FERIE, Decimal(1))
    assert _take(_event("1", donation), _event("1", donation, 11)) == Decimal(5)
    assert _take(own, _event("1", donation), _event("1", donation, 11)) == Decimal(4)


def test_annual_receipts_cannot_exceed_thirty_even_if_some_were_returned() -> None:
    """Returns do not restore capacity for another grant in the same year."""
    donation = FerieDonation(Decimal("30.01"), Decimal(28), Decimal("1.01"))
    with pytest.raises(InvalidInputError, match="annual limit of 30 days"):
        _take(_event("1", donation))


@pytest.mark.parametrize("returned", ["0.99", "1.01"])
def test_return_must_match_the_entire_unused_part(returned: str) -> None:
    """At the close of the need, neither under-returns nor over-returns fit."""
    donation = FerieDonation(Decimal(30), Decimal(28), Decimal(returned))
    with pytest.raises(InvalidInputError, match="return the unused 1 day"):
        donation.check_usage(Decimal(1), annual_limit=30)


@pytest.mark.parametrize(("used", "returned"), [("0", "2"), ("1", "1"), ("2", "0")])
def test_exact_return_when_the_need_ends(used: str, returned: str) -> None:
    """Reconciliation also works without payroll leave in the closing period."""
    donation = FerieDonation(Decimal(30), Decimal(28), Decimal(returned))
    donation.check_usage(Decimal(used), annual_limit=30)


def test_multiple_spells_cannot_use_more_than_was_received() -> None:
    """Each spell fits alone but their sum exceeds the remaining 1.99 days."""
    donation = FerieDonation(Decimal(30), Decimal("28.01"))
    with pytest.raises(InvalidInputError, match=r"only 1\.99 donated days remain"):
        _take(_event("1", donation), _event("1", donation, 11))


def test_spells_in_one_period_must_share_the_same_annual_statement() -> None:
    """Different opening usage cannot be used to reset the remaining balance."""
    with pytest.raises(
        InvalidInputError, match="same annual donation statement"
    ) as caught:
        _take(
            _event("1", FerieDonation(Decimal(30), Decimal(28))),
            _event("1", FerieDonation(Decimal(30), Decimal(29)), 11),
        )
    assert (caught.value.field, caught.value.feature) == _DONATION_ERROR


def test_the_clause_does_not_apply_to_other_agreements_or_permit_buckets() -> None:
    """The new fact is neither a generic transfer rule nor a permit credit."""
    grant = FerieDonation(Decimal(2), Decimal(0))
    with pytest.raises(InvalidInputError, match="no donated ferie rule") as caught:
        _take(_event("1", grant), ccnl="commercio-confcommercio", level="4")
    assert (caught.value.field, caught.value.feature) == _DONATION_ERROR
    with pytest.raises(InvalidInputError, match="no donated ferie rule"):
        _check_donation((_event("1", grant),), None)
    with pytest.raises(InvalidInputError, match="only be used for ferie") as caught:
        LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(1), donation=grant)
    assert (caught.value.field, caught.value.feature) == _DONATION_ERROR


@pytest.mark.parametrize("field", ["received", "used_before", "returned"])
def test_quantities_must_be_nonnegative(field: str) -> None:
    """A minus sign must not disguise an excess grant or a missing return."""
    stated = {"received": Decimal(1), "used_before": Decimal(0), "returned": Decimal(0)}
    stated[field] = Decimal("-0.01")
    with pytest.raises(InvalidInputError, match=rf"FerieDonation\.{field}") as caught:
        FerieDonation(**stated)
    assert caught.value.feature == "leave"


def test_zero_use_cannot_hide_a_negative_quantity_or_an_exhausted_grant() -> None:
    """The grant is fully spent at 30; 30.01 is invalid even with no new use."""
    spent = FerieDonation(Decimal(30), Decimal(30), Decimal(0))
    spent.check_usage(Decimal(0), annual_limit=30)
    with pytest.raises(InvalidInputError, match=r"FerieDonation\.used"):
        spent.check_usage(Decimal("-0.01"), annual_limit=30)
    with pytest.raises(InvalidInputError, match=r"only -0\.01 donated days remain"):
        FerieDonation(Decimal(30), Decimal("30.01")).check_usage(
            Decimal(0), annual_limit=30
        )


def test_the_optional_statement_has_a_checked_type() -> None:
    """A number alone is not evidence of prior usage or returned days."""
    with pytest.raises(InvalidInputError, match=r"LeaveTakenEvent\.donation") as caught:
        LeaveTakenEvent(_DAY, _FERIE, Decimal(1), donation=1)  # type: ignore[arg-type]
    assert (caught.value.field, caught.value.feature) == _DONATION_ERROR


def test_a_donated_spell_listed_first_does_not_stop_the_personal_one() -> None:
    """The order of the events does not change what is taken from the balance."""
    donation = FerieDonation(Decimal(30), Decimal(0))
    own = LeaveTakenEvent(_DAY.replace(day=11), _FERIE, Decimal(1))

    assert _take(_event("1", donation), own) == Decimal(4)
