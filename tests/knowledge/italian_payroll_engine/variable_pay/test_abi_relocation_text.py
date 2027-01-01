"""Signed coordinated ABI art. 119(5), PDF pp. 280-281; annex 7 p. 306."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent, TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("days", "dependants", "expected"),
    [(3, 0, "238.20"), (15, 1, "1905.60"), (30, 2, "5240.40")],
    ids=["solo-minimum", "family-minimum", "family-two-dependants"],
)
def test_the_employer_stated_move_days_pay_the_signed_diaria(
    days: int, dependants: int, expected: str
) -> None:
    """3A1 small centre: EUR 79.40 x 3; 15 x 79.40 x 1.6.

    30 x 79.40 x 2.2. Employer verifies moved children and days used.
    Other eligible family members can be stated through dependants.
    """
    move = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=days,
        relocation=True,
        outside_municipality=True,
        meals_lodging="none",
        dependent_children=dependants,
    )
    result = commercio_run(move, ccnl_id="bancari-abi", level_code="3A1")
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "travel_allowance_item"
        ),
        Decimal(0),
    ) == Decimal(expected)


@pytest.mark.parametrize(
    ("roles", "expected"),
    [(frozenset(), "100.40"), (frozenset({"integration_2019"}), "127.04")],
)
@pytest.mark.parametrize("children", [0, 1])
def test_unified_area_family_share_uses_the_workers_own_rate(
    roles: frozenset[str], expected: str, children: int
) -> None:
    """A moving relative adds 60% of EUR 62.75 or the preserved EUR 79.40."""
    move = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=1,
        relocation=True,
        outside_municipality=True,
        meals_lodging="none",
        dependants=1 - children,
        dependent_children=children,
    )
    result = commercio_run(move, ccnl_id="bancari-abi", level_code="1e2A", roles=roles)
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal(expected)]


def test_a_moving_partner_is_paid_at_the_stated_family_diaria() -> None:
    """Art. 119(5): 79.40 x 1.6 x 15 = EUR 1,905.60.

    A separately settled total can also be supplied as daily_amount.
    """
    move = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=15,
        relocation=True,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal("127.04"),
    )
    result = commercio_run(move, ccnl_id="bancari-abi", level_code="3A1")
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "travel_allowance_item"
        ),
        Decimal(0),
    ) == Decimal("1905.60")


@pytest.mark.parametrize(
    ("missing_days", "expected"),
    [(10, "1470.30"), (15, "2205.45")],
)
def test_missing_quadri_transfer_notice_pays_the_daily_allowance(
    missing_days: int, expected: str
) -> None:
    """Art. 97(3), p. 233: 10 or 15 missing days x EUR 147.03 QD diaria.

    Annex 7 p. 306 prints 147.03 in a 200,001-500,000 town. Employer
    verifies both the actual missing calendar days and the destination town.
    """
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="QD1")
    paid = commercio_run(
        BonusEvent(date(2026, 3, 15), Decimal(expected)),
        ccnl_id="bancari-abi",
        level_code="QD1",
    )
    assert Decimal("147.03") * missing_days == Decimal(expected)
    assert paid.period_gross - ordinary.period_gross == Decimal(expected)


@pytest.mark.parametrize(
    ("days", "children", "adults", "expected"),
    [
        (10, 0, 0, "1336.70"),
        (1, 1, 0, "213.87"),
        (1, 0, 1, "213.87"),
        (1, 1, 1, "294.07"),
    ],
    ids=[
        "quadro-settlement",
        "quadro-with-one-moving-child",
        "quadro-with-one-adult",
        "quadro-with-child-and-household-help",
    ],
)
def test_the_quadro_settlement_days_take_the_quadro_rate(
    days: int, children: int, adults: int, expected: str
) -> None:
    """Art. 97(4), pp. 233-234; annex 7 p. 306: QD EUR 133.665/day.

    DECLARED READING: cents rounded half up to EUR 133.67. Ten days
    pay EUR 1,336.70; one with a child pays 133.67 + 80.20 = 213.87.
    A child and household help each add 60% of EUR 133.67 (EUR 80.20),
    so one moving day pays EUR 133.67 + 2 x EUR 80.20 = EUR 294.07.
    The employer states how many settlement and moving days were needed.
    """
    move = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=days,
        relocation=True,
        outside_municipality=True,
        meals_lodging="none",
        dependent_children=children,
        dependants=adults,
    )
    result = commercio_run(move, ccnl_id="bancari-abi", level_code="QD1")
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "travel_allowance_item"
        ),
        Decimal(0),
    ) == Decimal(expected)


def test_documented_first_year_rent_difference_is_stated_by_employer() -> None:
    """Art. 119(6-7) p. 281: 1500 new minus 1200 former = 300 monthly.

    Employer verifies similar accommodation and supporting leases, then
    supplies the positive payable amount; year-three reduction is not proved.
    """
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    rent = BonusEvent(date(2026, 3, 15), Decimal(300))
    supplemented = commercio_run(rent, ccnl_id="bancari-abi", level_code="3A1")
    assert supplemented.period_gross - ordinary.period_gross == Decimal(300)
