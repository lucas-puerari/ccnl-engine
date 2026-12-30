"""Whole-month Commercio sickness, level 4, minimum plus contingenza only.

February: €1,257.46 + €524.22 = €1,781.68; 24/26 gives €1,644.63.
The €137.05 balance now goes to the last 100% sickness band: €188.55 +
€137.05 = €325.60. November: €1,292.46 + €524.22 = €1,816.68; 25/26
is €1,746.81 and €180.63 + €69.87 = €250.50. INPS is unchanged.
August has 27 Monday-to-Saturday days but the deduction remains €1,781.68.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL


class MinimumAndContingenza(BundledKnowledgeRepository):
    """Use only the two contractual pay lines of the example."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Keep the minimum and contingenza for level 4.

        Returns:
            The bundled contract with only those two lines at that level.
        """
        contract = super().load_ccnl(ccnl_id)
        return contract.model_copy(
            update={
                "levels": tuple(
                    level.model_copy(
                        update={
                            "fixed_allowances": tuple(
                                item
                                for item in level.fixed_allowances
                                if item.code == "CONTINGENZA_EDR"
                            )
                        }
                    )
                    if level.code == "4"
                    else level
                    for level in contract.levels
                )
            }
        )


@pytest.mark.parametrize(
    ("month", "end", "pay", "waiting", "insurer", "top_up", "gross", "net"),
    [
        (2, 28, "1781.68", "137.05", "958.44", "325.60", "1421.09", "1326.10"),
        (11, 30, "1816.68", "139.74", "1050.81", "250.50", "1580.79", "1459.11"),
        (8, 31, "1781.68", "137.05", "1097.00", "192.92", "1426.97", "1369.29"),
    ],
)
def test_no_ordinary_pay_remains_in_a_covered_month(
    month: int,
    end: int,
    pay: str,
    waiting: str,
    insurer: str,
    top_up: str,
    gross: str,
    net: str,
) -> None:
    """Gross after the deduction is waiting + INPS + top-up.

    February: €137.05 + €958.44 + €325.60 = €1,421.09; subtract €45.17
    contributions, €46.93 IRPEF and €2.89 funds for €1,326.10. November:
    €139.74 + €1,050.81 + €250.50 = €1,580.79; subtract €51.71, €67.06
    and €2.91 for €1,459.11.
    """
    episode = SicknessEpisode(
        "S",
        date(2026, month, 1),
        date(2026, month, end),
        inps_base=InpsSicknessBase(Decimal("1781.68"), Decimal(0)),
    )
    facts = replace(RESIDENT_ALGHERO, events=(episode,))
    result = PayrollEngine(repository=MinimumAndContingenza()).calculate_period(
        period(commercio_l4(), month, facts=facts)
    )
    amounts = {
        item.item_id.rsplit("_", 1)[-1]: item.amount
        for item in result.pay_items
        if "_evt" in item.item_id
    }
    assert amounts == dict(
        zip(
            ("abs", "crnz", "inps", "intg"),
            map(Decimal, (pay, waiting, insurer, top_up)),
            strict=True,
        )
    )
    assert result.paid_gross == Decimal(gross)
    assert result.period_net == Decimal(net)
    codes = {issue.code for issue in result.issues}
    assert "sickness_month_quota_mismatch" not in codes
