"""A raise to the minimum is kept only when the pay can bear its contributions."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.minimum_base.results import (
    MinimumBase,
    MinimumBaseReason,
)

_RAISED = MinimumBase(
    actual=Decimal(100),
    bound=Decimal(1500),
    reason=MinimumBaseReason.RAISED_TO_MINIMUM,
    minimum=Decimal(1500),
    days=26,
)


@pytest.mark.parametrize(
    ("reason", "employee"),
    [
        (MinimumBaseReason.RAISED_TO_MINIMUM, "100"),
        (MinimumBaseReason.ABOVE_MINIMUM, "137.85"),
    ],
    ids=["contributions-equal-to-the-pay", "not-raised"],
)
def test_the_minimum_is_kept(reason: MinimumBaseReason, employee: str) -> None:
    """The contributions may take the whole pay, not more."""
    minimum = MinimumBase(Decimal(100), Decimal(1500), reason)

    assert minimum.within_pay(Decimal(employee)) is minimum


def test_contributions_above_the_pay_refuse_the_raise() -> None:
    """A cent above the pay of 100: the base of 1,500 is not determined."""
    refused = _RAISED.within_pay(Decimal("100.01"))

    assert refused.reason is MinimumBaseReason.ABOVE_PAY
    assert refused.above_pay == (Decimal(1500), Decimal("100.01"))
    assert (refused.minimum, refused.days, refused.hours) == (None, None, None)
    assert refused.base == Decimal(100)
    assert refused.undetermined
