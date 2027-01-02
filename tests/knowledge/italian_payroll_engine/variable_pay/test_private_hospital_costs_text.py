"""Joint AIOP-ARIS CCNL employer costs and worker charges, Arts. 28, 32, 34, 68."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    BoardTakenEvent,
    DocumentedRefund,
    TravelAllowanceEvent,
)
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def _base(result: PeriodResult, capability: str, key: str = "base") -> object:
    """Find the input amount used by a run's tax or accrual decision.

    Returns:
        The named input to the requested calculation.
    """
    (decision,) = (d for d in result.decisions if d.capability == capability)
    return decision.inputs[key]


@pytest.mark.parametrize(
    ("meals", "months", "net_charge"),
    [(2, 0, "3.10"), (0, 1, "46.48"), (2, 1, "49.58")],
    ids=["meals", "lodging", "both"],
)
def test_only_net_pay_bears_the_worker_share(
    meals: int, months: int, net_charge: str
) -> None:
    """Art. 68 p. 97: two meals at 1.55 and/or one month of housing at 46.48."""
    event = BoardTakenEvent(_DAY, meals=meals, lodging_months=months)
    plain = commercio_run(ccnl_id=_CCNL, level_code="D")
    charged = commercio_run(event, ccnl_id=_CCNL, level_code="D")
    assert plain.period_gross == charged.period_gross == Decimal("1953.87")
    assert plain.period_net - charged.period_net == Decimal(net_charge)
    assert _base(charged, "tfr") == Decimal("1953.87")
    assert _base(charged, "inps_employee") == Decimal(1954)
    assert _base(charged, "irpef", "projected_taxable") == _base(
        plain, "irpef", "projected_taxable"
    )


@pytest.mark.parametrize(
    ("code", "receipts", "exempt"),
    [
        ("recalled_from_leave", (46, 19, 10), 75),
        ("telework_communication", (16, 9), 15),
        ("required_training_expenses", (45, 50, 10), 105),
    ],
    ids=["leave-recall", "phone", "training"],
)
def test_receipts_are_repaid_and_only_the_taxable_share_enters_inps_and_irpef(
    code: str, receipts: tuple[int, ...], exempt: int
) -> None:
    """Repay €75, €25 or €105; of the phone bill €10 enters taxable bases.

    March D has €1,953.87 ordinary TFR pay. The €10 taxable adds €0.97
    of INPS after whole-euro rounding, leaving €9.03 of taxable income.
    """
    total = sum(receipts)
    refund = TravelAllowanceEvent(
        _DAY,
        1,
        code != "telework_communication",
        "none",
        documented_refund=DocumentedRefund(code, Decimal(total), Decimal(exempt)),
    )
    result = commercio_run(refund, ccnl_id=_CCNL, level_code="D")
    plain = commercio_run(ccnl_id=_CCNL, level_code="D")
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        Decimal(total),
        Decimal(exempt),
        Decimal(total - exempt),
    )
    assert result.period_gross == Decimal("1953.87") + total
    assert _base(result, "inps_employee") == Decimal(1954 + total - exempt)
    assert _base(result, "tfr") == Decimal("1953.87")
    assert _base(result, "irpef", "projected_taxable") == Decimal(
        "22931.10" if exempt < total else "22922.07"
    )
    assert result.period_net - plain.period_net == (
        Decimal("21.88") if exempt < total else Decimal(total)
    )
