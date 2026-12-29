"""EBNA: the 10% the artisan firms owe INPS on a part of the quota.

EBNA, "Contributo di solidarietà", after the accord of 17 December 2021: the
contribution is on the "Quota EBNA Prestazioni e funzionamento EBR", not on the
whole 139.80 a year: "Imprese Artigiane € 43,84 : 12 (mesi) x 10% = € 0,37".

The other 95.96 a year owe nothing.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.pay_item.rounding.policies import money
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_YEAR = Decimal("139.80")


@pytest.mark.parametrize(
    ("ccnl_id", "level", "subsector"),
    [
        ("metalmeccanico-artigianato", "5", None),
        ("pulizia-artigianato-confartigianato", "5", None),
        ("logistica-trasporto-confetra", "3S", "artigianato"),
        ("logistica-trasporto-confetra-viaggiante", "C3", "artigianato"),
    ],
)
def test_the_solidarity_on_the_quota(
    ccnl_id: str, level: str, subsector: str | None
) -> None:
    """0.37 a month beside 11.65, an expense of the firm alone."""
    employer = EmployerProfile(
        headcount=Headcount(8),
        subsector=subsector,
        contractual_funds=frozenset({"ebna", "sanarti"}),
    )
    result = commercio_run(ccnl_id=ccnl_id, level_code=level, employer=employer)
    paid = {i.item_id: i.amount for i in result.pay_items if i.item_id[:4] == "ebna"}

    assert sorted(paid.values()) == [Decimal("0.37"), Decimal("11.65")]
    assert money(Decimal("43.84") / 12 / 10) == Decimal("0.37")
    assert Decimal("11.65") == _YEAR / 12
