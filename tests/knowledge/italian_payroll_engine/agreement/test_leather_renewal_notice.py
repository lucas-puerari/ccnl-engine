"""Pelli e cuoio: the renewal of 9 November 2026 is signed and not published.

The unions announce new minimi from December 2026; the signed text is on no
site of the parties and not at the CNEL.  The run says so from that month and
keeps the ERN of December 2025: level 3, 1911.70.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.parametrize(("month", "noticed"), [(11, False), (12, True)])
def test_the_awaited_renewal_is_noticed_from_december(
    month: int, noticed: bool
) -> None:
    """November is whole; December carries the limitation on the old minimo."""
    result = regular_period(
        ccnl_id="pelli-cuoio-industria-assopellettieri", level_code="3", month=month
    )
    base = next(i for i in result.pay_items if i.kind == "base_salary_earning")
    ids = {limitation.id for limitation in result.limitations}
    assert base.amount == Decimal("1911.70")
    renewal = "pelli-cuoio-industria-assopellettieri/renewal_2026_2029"
    assert (renewal in ids) is noticed
