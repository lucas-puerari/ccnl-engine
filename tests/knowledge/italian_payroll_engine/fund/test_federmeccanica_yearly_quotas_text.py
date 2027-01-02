"""Federmeccanica, text of 22 November 2025: the two quotas paid once a year.

Sez. IV Tit. VI art. 7 (p. 167): MetApprendo, 1.50 a year from the firm by
April for the staff in force on 31 December before.  Allegato 2 (pp. 197-198):
30.00 withheld with the pay of June 2026 from who is not a member of a union
and has not refused.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")


@pytest.mark.parametrize(
    ("month", "hired", "quota"),
    [
        (4, date(2025, 12, 31), "1.50"),
        (4, date(2026, 1, 1), "0"),
        (3, date(2025, 12, 31), "0"),
    ],
    ids=["april", "hired-in-the-year", "march"],
)
def test_the_quota_of_metapprendo(month: int, hired: date, quota: str) -> None:
    """Paid in April for who was in force on 31 December."""
    result = run(month, hired=hired)

    assert sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("metapprendo")),
        Decimal(0),
    ) == Decimal(quota)


@pytest.mark.parametrize(
    ("funds", "withheld"),
    [(frozenset({"union_quota"}), ["30.00"]), (frozenset[str](), [])],
    ids=["not-refused", "refused"],
)
def test_the_union_quota_of_june(funds: frozenset[str], withheld: list[str]) -> None:
    """Withheld in June when the firm states the worker owes it."""
    result = run(6, funds=funds)

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("union_quota")
    ] == [Decimal(a) for a in withheld]
