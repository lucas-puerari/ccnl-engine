"""The selective research allowance is distinct from the I-III allowance."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def test_awarded_cter_allowance_pays_twelve_instalments() -> None:
    """CCNL 13 May 2009, art. 5(1), PDF p. 3: €150 * 12 = €1,800 annually.

    C3 p. 27: IV €31,148.85 / 12 = €2,595.74 with no IVP in the thirteenth.
    """
    roles = frozenset({"cter_iv_ivp_awarded"})
    regular = commercio_run(ccnl_id="enti-ricerca-aran", level_code="IV", roles=roles)
    assert [
        item.amount
        for item in regular.pay_items
        if getattr(item, "allowance_code", None) == "IND_CTER_IVP"
    ] == [Decimal("150.00")]
    extra = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        roles=roles,
    )
    without = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
    )
    assert extra.period_gross == without.period_gross == Decimal("2595.74")
