"""Chimica art. 62: the shares of FASCHIM, the health fund of the sector.

Point 4 of the text 2025-2028: "a carico delle imprese 270 euro annui", "a
carico dei lavoratori 48 euro annui", from 1 January 2020.  A twelfth a month is
22.50 and 4.00; the INPS solidarity contribution on the share of the firm is
10%, 2.25.  Only who asks to join is in the fund: "tutti i lavoratori non in
prova con orario di lavoro pari o superiore al 50% dell'orario normale legale",
and the fixed terms of six months or more.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WeeklyHours
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_MEMBER: dict[str, Any] = {"contractual_funds": frozenset({"faschim"})}
_NOTICE = "contractual_funds_on_statement"


def _shares(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id: i.amount for i in result.pay_items if "faschim" in i.item_id}


@pytest.mark.parametrize(
    ("level", "sector"),
    [("D1", None), ("D1", "fibre"), ("D1", "abrasivi"), ("D", "lubrificanti")],
    ids=["D1", "fibre", "abrasivi", "lubrificanti"],
)
def test_the_shares_of_who_joined(level: str, sector: str | None) -> None:
    """22.50 of the firm, its 2.25 of solidarity and 4.00 off the pay."""
    result = month(9, level, sector, employer=_MEMBER)

    assert sorted(_shares(result).values()) == [
        Decimal("2.25"),
        Decimal("4.00"),
        Decimal("22.50"),
    ]


def test_the_thirteenth_owes_no_share() -> None:
    """The year has twelve instalments."""
    assert _shares(month(12, kind="thirteenth", employer=_MEMBER)) == {}


@pytest.mark.parametrize(
    ("ended", "employment"),
    [
        (
            None,
            {
                "employment_period": EmploymentPeriod(
                    date(2026, 8, 1), probation_until=date(2026, 10, 31)
                )
            },
        ),
        (date(2026, 12, 31), {"contract_type": FixedTerm()}),
        (
            None,
            {
                "weekly_hours": WeeklyHours(Decimal(19)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            },
        ),
    ],
    ids=["probation", "short-term", "under-half-time"],
)
def test_who_is_not_covered(ended: date | None, employment: dict[str, Any]) -> None:
    """No share in the probation, on five months, nor under 20 hours a week."""
    result = month(
        9,
        hired=date(2026, 8, 1),
        ended=ended,
        employment=employment,
        employer=_MEMBER,
    )

    assert _shares(result) == {}


def test_an_unnamed_fund_is_only_announced() -> None:
    """The run says how to state it, posts nothing and stays payable."""
    result = month(9)

    assert _shares(result) == {}
    assert [i.blocks for i in result.issues if i.code == _NOTICE] == [False]
