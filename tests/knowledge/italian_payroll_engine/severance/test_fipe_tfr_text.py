"""FIPE art. 217 cc. 1-2 (CCNL 8 February 2018, PDF p. 148).

"(1) In ogni caso di cessazione del rapporto di lavoro il prestatore di
lavoro ha diritto ad un trattamento di fine rapporto. (2) Il trattamento di
cui al comma precedente verrà calcolato in base a quanto stabilito dalla
legge 29 maggio 1982 n. 297."  Level 4, March 2026: 1,652.69 / 13.5 =
122.42, less 0.5% of the rounded IVS base of 1,653 (8.27): 114.15.  The
scatti left out of the base by c. 5 ran from 1 January 2018 to 31 October
2021 only.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.fipe_cases import run


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_month_accrues_the_tfr_of_law_297() -> None:
    """The month's quota is the pay over 13.5 less the 0.5% IVS deduction."""
    result = run(3)
    (item,) = (i for i in result.pay_items if i.item_id.startswith("tfr_"))

    assert item.amount == Decimal("114.15")
