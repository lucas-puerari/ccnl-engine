"""Signed coordinated ABI arts. 21, 29, 37, 50, 52, 55, 56.

The national text sets no amount for these employer or second-level awards.
The employer supplies the *payable* gross amount, after applying its own
agreement's eligibility, annual results and evaluation. Examples below use
illustrative company amounts, not invented national minimums. Art. 52 c. 8
leaves TFR inclusion to the company agreement.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from ccnl_engine.events import BonusEvent
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def _month(*events: BonusEvent) -> Decimal:
    return regular_period(
        ccnl_id="bancari-abi", level_code="3A1", month=6, events=events
    ).period_gross


@pytest.mark.parametrize(
    ("clause", "amount", "kind"),
    [
        ("art. 52 negotiated company award", "500", "productivity_bonus"),
        ("art. 37 agency worker negotiated award", "300", "productivity_bonus"),
        ("art. 21 sending company award", "500", "productivity_bonus"),
        ("art. 21 receiving company incentive", "120", "bonus"),
        ("art. 56 alternative negotiated result", "420", "productivity_bonus"),
        ("art. 55 company incentive", "120", "bonus"),
    ],
)
def test_the_company_supplied_award_enters_the_period(
    clause: str, amount: str, kind: Literal["bonus", "productivity_bonus"]
) -> None:
    """The signed clauses delegate amounts: e.g. 500 + 2,742.34 = 3,242.34."""
    assert clause
    event = BonusEvent(date(2026, 6, 15), Decimal(amount), kind=kind)
    assert _month(event) - _month() == Decimal(amount)


def test_a_detached_worker_receives_both_company_awards() -> None:
    """Art. 21 c. 2: 500.00 from sender + 120.00 from recipient = 620.00."""
    sender = BonusEvent(date(2026, 6, 15), Decimal(500), kind="productivity_bonus")
    recipient = BonusEvent(date(2026, 6, 15), Decimal(120))
    assert _month(sender, recipient) - _month() == Decimal(620)
