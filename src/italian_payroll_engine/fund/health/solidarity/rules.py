"""The solidarity contribution of a fund on which INPS disagrees.

FASC (Logistica art. 66): letters of the Ministry of Labour of 2000 and 2002
leave the share of the firm out of the 10% solidarity contribution, a message
of INPS of July 2002 asks for it (fasc.it, "Trattamento Fiscale").  The run
does not charge it and names the amount.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.pay_item.models import PayItem

__all__ = ["SOLIDARITY_DISPUTED", "solidarity_notice"]

#: Code of the notice of the contribution left out.
SOLIDARITY_DISPUTED = "contractual_fund_solidarity_disputed"


def solidarity_notice(
    funds: tuple[ContractualFund, ...], items: Iterable[PayItem], run_id: str
) -> tuple[CalculationIssue, ...]:
    """Return the notices of the solidarity contributions left out of the run.

    Returns:
        One that does not block for each fund with a ``disputed_solidarity``
        whose firm share the run charges, with the amount.
    """
    charged = {item.item_id: item.amount for item in items}
    shares = [(f, charged.get(f"{f.code}_{run_id}_er")) for f in funds]
    return tuple(
        CalculationIssue(
            code=SOLIDARITY_DISPUTED,
            message=(
                f"{fund.code}: INPS asks for the solidarity contribution on the "
                "share of the firm, which the Ministry of Labour excludes; it is "
                "not charged, and would cost the firm EUR "
                f"{money(share * fund.disputed_solidarity)}"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="contractual_funds",
            blocks=False,
        )
        for fund, share in shares
        if share is not None and fund.disputed_solidarity
    )
