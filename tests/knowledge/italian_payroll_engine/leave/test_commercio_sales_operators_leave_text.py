"""Commercio, operatori di vendita: the paid permits of protocol art. 6.

2026 text, PDF pp. 493-494: in place of the four abolished holidays
"altrettanti giorni ovvero mezze giornate di permesso individuale
retribuito", and "ulteriori permessi per complessive 9 giornate all'anno"
(2 from 1 July 1984, 2 from 1985, 2 from 1986, 3 from 1992); "un dodicesimo
dei permessi ... per ogni mese intero di servizio prestato".  The protocol
sets no headcount threshold and no ramp for new hires: a new OV1 or OV2 hire
accrues 72 hours a year (6 a month) where a level 4 hire since 2011 accrues
none in the first two years (art. 161).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.support import regular_period


def _accrued(level_code: str, bucket: LeaveBucket) -> Decimal:
    """Return the hours of ``bucket`` a January 2026 hire accrues in January.

    Returns:
        The hours credited to ``bucket`` by the run.
    """
    result = regular_period(level_code=level_code)
    (balance,) = (
        b for b in result.closing_state.accrual.leave.balances if b.bucket is bucket
    )
    return Decimal(balance.accrued_twelfths) / 12


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("level_code", ["OV1", "OV2"])
def test_a_new_sales_operator_accrues_the_nine_days(level_code: str) -> None:
    """72 hours a year, a twelfth a month: 6 hours in January."""
    assert _accrued(level_code, LeaveBucket.ROL) == Decimal(6)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("level_code", ["OV1", "OV2"])
def test_a_new_sales_operator_accrues_the_four_holidays(level_code: str) -> None:
    """32 hours a year for the abolished holidays: 2 h 40 min in January."""
    assert _accrued(level_code, LeaveBucket.EX_FESTIVITA) == Decimal(32) / 12


@pytest.mark.census("commercio-confcommercio")
def test_a_new_level_4_hire_accrues_no_rol() -> None:
    """Art. 161: the ramp of the hires since 2011 still applies to level 4."""
    assert _accrued("4", LeaveBucket.ROL) == Decimal(0)
