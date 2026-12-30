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

from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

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


@pytest.mark.parametrize(
    ("condition", "payable"),
    [
        ("negative ordinary result", "0"),
        ("negative professional rating", "0"),
        ("last positive rating after long sickness", "500"),
    ],
)
def test_the_employer_supplies_the_award_after_its_eligibility_decision(
    condition: str, payable: str
) -> None:
    """Arts. 52(6), 52(10), 84(4-5), pp. 131-132, 211.

    An illustrative agreed EUR 500 award pays zero after either exclusion;
    the last positive rating instead retains EUR 500. The employer must
    determine the rating and ordinary result before submitting BonusEvent.
    """
    assert condition
    events = (
        (BonusEvent(date(2026, 6, 15), Decimal(payable), kind="productivity_bonus"),)
        if Decimal(payable)
        else ()
    )
    assert _month(*events) - _month() == Decimal(payable)


@pytest.mark.parametrize(
    ("absence", "payable"),
    [
        ("two whole unpaid months", "1000"),
        ("two whole paid months", "1200"),
        ("five paid months: first three protected", "1000"),
        ("five months maternity: entirely protected", "1200"),
        ("five months of ferie: entirely protected", "1200"),
        ("entire year absent", "0"),
    ],
)
def test_the_company_supplies_the_award_after_absence_proration(
    absence: str, payable: str
) -> None:
    """Art. 52(9), p. 132: illustrative EUR 1,200 / 12 = EUR 100/month.

    Two unpaid months cost EUR 200; two paid months cost nothing. For five
    paid months, only months four and five cost EUR 200. Maternity and ferie
    never reduce the EUR 1,200.
    A whole year absent does not retain the first three paid months. The
    employer knows the payable company award and supplies BonusEvent.
    """
    assert absence
    events = (
        (BonusEvent(date(2026, 6, 15), Decimal(payable), kind="productivity_bonus"),)
        if Decimal(payable)
        else ()
    )
    assert _month(*events) - _month() == Decimal(payable)


def test_a_detached_worker_receives_both_company_awards() -> None:
    """Art. 21 c. 2: 500.00 from sender + 120.00 from recipient = 620.00."""
    sender = BonusEvent(date(2026, 6, 15), Decimal(500), kind="productivity_bonus")
    recipient = BonusEvent(date(2026, 6, 15), Decimal(120))
    assert _month(sender, recipient) - _month() == Decimal(620)
