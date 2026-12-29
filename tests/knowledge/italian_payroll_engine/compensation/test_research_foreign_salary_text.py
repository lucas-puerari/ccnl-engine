"""Research collection 2017, notes to CCNL 7 April 2006 arts. 11, 17, p. 140."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("enti-ricerca-aran")


@pytest.mark.parametrize(
    ("level", "gross", "inps", "tax", "tfr", "net"),
    [
        ("VIII", "1760.26", "172.04", "72.18", "139.28", "1516.04"),
        ("III", "2896.37", "276.00", "476.80", "223.43", "2143.57"),
    ],
    ids=["VIII", "III"],
)
def test_research_overseas_cash_tax_pension_and_tfr(
    level: str, gross: str, inps: str, tax: str, tfr: str, net: str
) -> None:
    """Notes to arts. 11/17, p. 140: EUR 120 is unpaid, but still pensionable.

    At unchanged employee contributions, cash and taxable pay each fall by
    EUR 120, the INPS base and the TFR accrual remain unchanged; the tax
    reduction means the net falls by less than EUR 120. For level VIII:
    EUR 1,760.26 - 172.04 INPS - 72.18 IRPEF = EUR 1,516.04 net;
    for level III: 2,896.37 - 276.00 - 476.80 = EUR 2,143.57 net.
    """

    def pay(abroad: bool) -> PeriodResult:
        """Compute one monthly research salary with stated personal IIS.

        Returns:
            The payroll result for this worker.
        """
        return ENGINE.calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 31),
                employment=Employment(
                    ccnl_id="enti-ricerca-aran",
                    level_code=level,
                    contract_type=Permanent(),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EMPLOYER,
                facts=PeriodFacts(
                    foreign_service=abroad, foreign_iis_monthly=Decimal("120.00")
                ),
            )
        )

    home = pay(False)
    away = pay(True)
    assert away.period_gross == Decimal(gross) == home.period_gross - Decimal(120)
    assert away.closing_state.cash.earnings.taxable == (
        home.closing_state.cash.earnings.taxable - Decimal(120)
    )
    assert away.contribution_breakdown == home.contribution_breakdown
    assert away.contribution_breakdown.employee == Decimal(inps)
    assert away.tax_computation.ordinary_tax == Decimal(tax)
    assert away.closing_state.cash.earnings.taxable == Decimal(gross) - Decimal(inps)
    assert (
        [i.amount for i in away.pay_items if i.item_id.startswith("tfr_")]
        == [Decimal(tfr)]
        == [i.amount for i in home.pay_items if i.item_id.startswith("tfr_")]
    )
    assert (
        away.period_net
        == Decimal(net)
        == (
            home.period_net
            - Decimal(120)
            + home.tax_computation.ordinary_tax
            - away.tax_computation.ordinary_tax
        )
    )
