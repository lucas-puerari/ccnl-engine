"""Chimica art. 61 point 3 A (CCNL 2018, PDF p. 156): the TFR paid to Fonchim.

"100% per i lavoratori con prima occupazione dopo il 28/4/1993", "33% per tutti
gli altri lavoratori", who may raise it to the whole.  D1 in September 2026:
2,420.26 / 13.5 less the 0.50% of 2,420.26 = 179.28 - 12.10 = 167.18; a third
of it, 33%, is 55.17.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


@pytest.mark.parametrize(
    ("share", "paid"), [("1", "167.18"), ("0.33", "55.17")], ids=["whole", "third"]
)
def test_the_tfr_paid_to_the_fund(share: str, paid: str) -> None:
    """The caller states the share the worker confers."""
    fund = PensionFundEnrolment(
        "FONCHIM",
        Decimal("0.012"),
        tfr_to_fund=True,
        enrolled_on=date(1998, 1, 1),
        tfr_share=Decimal(share),
    )
    result = month(9, employment={"pension_fund": fund})

    assert Decimal(paid) in [i.amount for i in result.pay_items]
