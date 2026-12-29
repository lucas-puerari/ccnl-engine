"""The notice of a solidarity contribution on which INPS disagrees."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.fund.health.solidarity.rules import solidarity_notice

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.pay_item.models import PayItem


def _fund(code: str, rate: str) -> ContractualFund:
    return cast(
        "ContractualFund",
        SimpleNamespace(code=code, disputed_solidarity=Decimal(rate)),
    )


def _item(item_id: str, amount: str) -> PayItem:
    return cast("PayItem", SimpleNamespace(item_id=item_id, amount=Decimal(amount)))


_ITEMS = (
    _item("a_run_er", "60.35"),
    _item("a_run_emp", "48.67"),
    _item("b_run_er", "10.00"),
    _item("c_run_emp", "5.00"),
)


def test_the_notice_gives_the_amount_left_out() -> None:
    """10% of the share of the firm alone, and it does not block."""
    funds = (_fund("a", "0.10"), _fund("b", "0"), _fund("c", "0.10"))
    (notice,) = solidarity_notice(funds, _ITEMS, "run")

    assert notice.code == "contractual_fund_solidarity_disputed"
    assert notice.message == (
        "a: INPS asks for the solidarity contribution on the share of the firm, "
        "which the Ministry of Labour excludes; it is not charged, and would "
        "cost the firm EUR 6.04"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.CONDITION
    assert notice.capability == "contractual_funds"
    assert notice.blocks is False


def test_no_notice_without_the_share_or_the_rate() -> None:
    """A fund not charged, or one no contribution is asked for."""
    assert solidarity_notice((_fund("c", "0.10"),), _ITEMS, "run") == ()
    assert solidarity_notice((_fund("b", "0"),), _ITEMS, "run") == ()
