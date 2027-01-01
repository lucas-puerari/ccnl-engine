"""Hand oracle: the bilateralità of the Industria alimentare (art. 74 quinquies).

FLAI text of the CCNL 2023-2027 (sha256 11792ad3…, PDF p. 158): EUR 2 a
month plus EUR 0.50 from 1 January 2025 for each permanent worker; the
prima dichiarazione comune sets EUR 1.50 in place of the 2 for a company
with better union-leave terms, so 2.00 from 2025.  June 2026, level 5,
FASA 16, Cassa maternità 4.50, Cassa rischio vita 30 / 12 = 2.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_reduced_bilateralita_of_2024() -> None:
    """Before the 0.50 of 2025: EUR 1.50."""
    (fund,) = (
        f
        for f in load_ccnl("alimentari-federalimentare").parameters.health_funds
        if f.code == "bilateralita_aspettativa_sindacale"
    )
    assert fund.employer is not None
    assert fund.employer.monthly is not None
    assert fund.employer.monthly.value_at(date(2024, 12, 31)) == Decimal("1.50")
    assert fund.group == "bilateralita"
