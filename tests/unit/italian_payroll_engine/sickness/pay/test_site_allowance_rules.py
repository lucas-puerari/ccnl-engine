"""Boundary and sign checks for a caller-stated site allowance."""

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.sickness.pay.site_allowance.rules import site_allowance_pay


def _pay(
    first: int,
    last: int,
    *,
    amount: Decimal | None = Decimal(300),
    paid: tuple[Decimal, Decimal, Decimal] = (Decimal(0), Decimal(200), Decimal(0)),
    code: str | None = "site",
    limit: int | None = 45,
    until: int | None = 60,
) -> tuple[Decimal, Decimal, Decimal]:
    """Apply a 30-day quota to indexed days of one segment.

    Returns:
        The resulting insurer, integration and waiting-period shares.
    """
    segment = Mock(
        first_index=first, first=date(2026, 2, 1), last=date(2026, 2, last - first + 1)
    )
    chain = Mock(allowances=(() if amount is None else ((Mock(code="site"), amount),)))
    rules = Mock(
        site_allowance_code=code,
        site_allowance_paid_days=limit,
        site_allowance_unpaid_until=until,
    )
    return site_allowance_pay(paid, segment, chain, rules, Decimal(30))


@pytest.mark.parametrize(
    ("first", "last", "remaining"),
    [
        (44, 45, "200"),
        (45, 46, "190"),
        (46, 50, "150"),
        (59, 61, "180"),
        (61, 62, "200"),
    ],
)
def test_only_days_46_to_60_are_cut(first: int, last: int, remaining: str) -> None:
    """The cut is EUR 10/day, including day 46 and excluding day 61."""
    assert _pay(first, last)[1] == Decimal(remaining)


def test_missing_amount_or_rule_does_not_change_pay() -> None:
    """An unstated element or disabled rule cannot reduce sick pay."""
    full = (Decimal(0), Decimal(200), Decimal(0))
    assert _pay(46, 50, amount=None) == full
    assert _pay(46, 50, code=None) == full
    assert _pay(46, 50, limit=None) == full
    assert _pay(46, 50, until=None)[1] == Decimal(150)


def test_cut_is_capped_at_employer_pay_and_uses_waiting_share() -> None:
    """Do not take INPS pay or create negative employer sick pay."""
    assert _pay(46, 50, paid=(Decimal(8), Decimal(5), Decimal(10))) == (
        Decimal(8),
        Decimal(0),
        Decimal(0),
    )
    assert _pay(46, 46, paid=(Decimal(0), Decimal(5), Decimal(10))) == (
        Decimal(0),
        Decimal(5),
        Decimal(0),
    )
