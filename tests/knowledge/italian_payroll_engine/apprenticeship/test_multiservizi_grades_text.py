"""Multiservizi, Allegato 8 of 19 July 2012: the level and the term.

CCNL of 8 June 2021, PDF pp. 119-123, March 2026.  "Inquadrato due livelli
sotto quello di destinazione finale, per la prima metà del periodo e ad un
livello inferiore per la seconda metà"; "con destinazione finale al secondo
livello saranno inquadrati al primo livello per tutto il periodo".  The terms
(p. 120): 24 months for level 2, 30 for 3 and 4, 36 for 5, 6 and 7.

The level with parameter 115 is of the second level (p. 33): 24 months at the
pay of level 1.  The months served with other firms count (p. 121): here the
worker is hired in January 2026 with all but two of them.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    IMPIEGATO,
    OPERAIO,
    month,
)

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]


@pytest.mark.parametrize(
    ("level", "months", "anip", "cooperative"),
    [
        ("2", 23, "1237.91", "1274.61"),
        ("2", 24, "1303.50", "1343.50"),
        ("2par115", 23, "1237.91", "1274.61"),
        ("2par115", 24, "1346.40", "1388.60"),
        ("3", 14, "1237.91", "1274.61"),
        ("3", 29, "1303.50", "1343.50"),
        ("3", 30, "1369.30", "1412.60"),
        ("4", 14, "1303.50", "1343.50"),
        ("4", 15, "1369.30", "1412.60"),
        ("4", 29, "1369.30", "1412.60"),
        ("4", 30, "1442.86", "1489.83"),
        ("5", 17, "1369.30", "1412.60"),
        ("5", 35, "1442.86", "1489.83"),
        ("5", 36, "1529.67", "1581.04"),
        ("6", 17, "1442.86", "1489.83"),
        ("6", 35, "1529.67", "1581.04"),
        ("6", 36, "1778.96", "1842.82"),
        ("7", 17, "1529.67", "1581.04"),
        ("7", 35, "1778.96", "1842.82"),
        ("7", 36, "1979.27", "2053.03"),
    ],
)
def test_the_pay_of_an_apprentice(
    level: str, months: int, anip: str, cooperative: str
) -> None:
    """Two levels below, one level below, the level itself at the end."""
    category = IMPIEGATO if level == "7" else OPERAIO
    contract = Apprentice(months, f"destinazione_{level}")

    for ccnl, gross in ((ANIP, anip), (COOP, cooperative)):
        result = month(ccnl, 3, level, category, contract_type=contract)
        assert result.period_gross == Decimal(gross)
