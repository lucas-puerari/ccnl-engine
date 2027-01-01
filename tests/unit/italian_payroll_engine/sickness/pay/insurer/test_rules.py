"""The INPS share of a sick segment and its part for the extra months."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.insurer.rules import inps_share, ratei_of
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_SEGMENT = SickDaySegment(
    date(2026, 6, 4),
    date(2026, 6, 13),
    4,
    SickDayKind.INDEMNIFIED,
    Decimal("0.5"),
    Decimal(1),
)


def test_the_share_is_of_the_base_known() -> None:
    """Ten days of 70 at half are 350; without it, half of the 600 of the CCNL."""
    terms = SicknessTerms()
    assert inps_share(_SEGMENT, Decimal(600), Decimal(70), terms) == Decimal(350)
    assert inps_share(_SEGMENT, Decimal(600), None, terms) == Decimal(300)


@pytest.mark.parametrize(
    ("base", "top_up", "ratei"),
    [("70", "1", "50"), ("70", "0", "0"), (None, "1", "0")],
    ids=["top-up", "no-top-up", "no-base"],
)
def test_the_ratei_follow_the_top_up(base: str | None, top_up: str, ratei: str) -> None:
    """A seventh of 350, only where the company tops the indemnity up."""
    daily = None if base is None else Decimal(base)
    seventh = Decimal(1) / 7

    part = ratei_of(_SEGMENT, daily, SicknessTerms(), Decimal(top_up), seventh)

    assert round(part, 10) == Decimal(ratei)
