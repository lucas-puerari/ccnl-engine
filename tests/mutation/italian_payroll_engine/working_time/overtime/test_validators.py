"""When the hours a caller states as rested are refused.

Two overtime hours of 10 March 2026: banked, they need a bank of the CCNL
(a share of the premium paid at once, 0 included) and a percentage band.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.overtime.validators import check_banked

_DAY = date(2026, 3, 10)


def _event(*, banked: bool) -> OvertimeEvent:
    return OvertimeEvent(_DAY, Decimal(2), banked=banked)


@pytest.mark.parametrize(
    ("banked", "share", "amount"),
    [
        (False, None, None),
        (False, None, Decimal(12)),
        (True, Decimal(0), None),
        (True, Decimal("0.50"), None),
    ],
    ids=["paid", "paid-by-amount", "rested-whole", "rested-half-premium"],
)
def test_the_hours_are_accepted(
    *, banked: bool, share: Decimal | None, amount: Decimal | None
) -> None:
    """Paid hours need no bank; a bank that pays nothing is still a bank."""
    check_banked(_event(banked=banked), share, amount)


@pytest.mark.parametrize("amount", [None, Decimal(12)], ids=["percentage", "amount"])
def test_without_a_bank_the_hours_are_to_be_paid(amount: Decimal | None) -> None:
    """No bank, or one no longer in force: the message says to pay the hours."""
    with pytest.raises(MissingRuleError) as raised:
        check_banked(_event(banked=True), None, amount)
    error = raised.value
    assert (error.as_of, error.feature) == (_DAY, "overtime")
    assert error.detail == (
        "The CCNL has no overtime bank in force for these hours: "
        "the hours are to be paid"
    )
    assert error.remediation == (
        "State the hours with banked=False; where the CCNL keeps its bank to some "
        "workers, state the facts that make the worker one of them."
    )


def test_a_band_of_an_amount_has_no_premium_to_bank() -> None:
    """A band in EUR per hour has no premium the bank could split."""
    with pytest.raises(MissingRuleError) as raised:
        check_banked(_event(banked=True), Decimal("0.50"), Decimal(12))
    error = raised.value
    assert (error.as_of, error.feature) == (_DAY, "overtime")
    assert error.detail == (
        "The overtime bank of the CCNL needs a percentage band for these hours"
    )
    assert error.remediation == "State the hours with banked=False."


@pytest.mark.parametrize("amount", [None, Decimal(12)], ids=["percentage", "amount"])
def test_hours_already_in_the_pay_have_no_hour_to_rest(amount: Decimal | None) -> None:
    """Multi-week hours are recovered in the schedule, not in the bank."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.MULTIWEEK, banked=True)
    with pytest.raises(MissingRuleError) as raised:
        check_banked(event, Decimal("0.50"), amount)
    error = raised.value
    assert (error.as_of, error.feature) == (_DAY, "overtime")
    assert error.detail == (
        "plurisettimanale hours are already in the pay of the schedule and take "
        "their premium alone: there is no hour to rest"
    )
    assert error.remediation == "State the hours with banked=False."
