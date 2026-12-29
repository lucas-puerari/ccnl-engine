"""Building trade: art. 81, the maternity leave "è pari al 100% della retribuzione".

ANCE coordinated text of 2025 (PDF p. 73), cooperatives (p. 72), CONFAPI ANIEM
(p. 133) and CNA (p. 122).  November 2026, whole month on leave, level 4.  An
impiegato of ANCE: 1,564.31 + 521.25 + 10.33 = 2,095.89 of pay; the INPS pays 80%
of it with the ratei of two extra months, 2,095.89 x 14 / 12 x 0.80 = 1,956.16, and
the employer 139.73.  An operaio has the ratei of no extra month (they are at the
Cassa Edile): 2,085.77 x 0.80 = 1,668.62 in the cooperatives, and 417.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_LEAVE = MaternityLeaveEvent(date(2026, 9, 1), date(2027, 1, 31))


@pytest.mark.parametrize(
    ("ccnl_id", "category", "inps", "top_up"),
    [
        ("edilizia-ance-impiegati", WorkerCategory.IMPIEGATO, "1956.16", "139.73"),
        ("edilizia-cooperative-ancpl", WorkerCategory.IMPIEGATO, "1946.72", "139.05"),
        ("edilizia-pmi-confapi-aniem", WorkerCategory.IMPIEGATO, "1918.61", "137.04"),
        ("edilizia-artigianato-cna", WorkerCategory.IMPIEGATO, "1926.71", "137.62"),
        ("edilizia-cooperative-ancpl", WorkerCategory.OPERAIO, "1668.62", "417.15"),
        ("edilizia-pmi-confapi-aniem", WorkerCategory.OPERAIO, "1644.52", "411.13"),
        ("edilizia-artigianato-cna", WorkerCategory.OPERAIO, "1651.46", "412.87"),
    ],
    ids=[
        "edilizia-ance-impiegati",
        "edilizia-cooperative-ancpl-impiegato",
        "edilizia-pmi-confapi-aniem-impiegato",
        "edilizia-artigianato-cna-impiegato",
        "edilizia-cooperative-ancpl-operaio",
        "edilizia-pmi-confapi-aniem-operaio",
        "edilizia-artigianato-cna-operaio",
    ],
)
def test_a_month_of_leave_is_topped_up_to_the_whole_pay(
    ccnl_id: str, category: WorkerCategory, inps: str, top_up: str
) -> None:
    """The indemnity of the INPS and the employer's share make the monthly pay."""
    result = run(
        "regular",
        11,
        ccnl=ccnl_id,
        events=(_LEAVE,),
        employment={"level_code": "4", "category": category},
    )
    paid = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}
    assert (paid["inps"], paid["intg"]) == (Decimal(inps), Decimal(top_up))
