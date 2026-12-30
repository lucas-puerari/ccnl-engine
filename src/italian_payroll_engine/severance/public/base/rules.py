"""Pay eligible for TFR in addition to the former TFS base."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.metadata.models import CCNLMeta
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain


def tfr_only_codes(meta: CCNLMeta) -> frozenset[str]:
    """Read the agreement's TFR-only classifications.

    Returns:
        The allowance codes eligible for TFR but not TFS.
    """
    return frozenset(
        code
        for group in meta.public_end_of_service_items
        if group.tfr_only
        for code in group.codes
    )


def tfr_only_pay(
    chain: MonthlyPayChain, meta: CCNLMeta, *, absence_only: bool = False
) -> Decimal:
    """Find the amounts paid under the agreement's TFR-only allowance codes.

    Returns:
        The sum of the classified allowances that enter this run's TFR pay.
    """
    codes = tfr_only_codes(meta)
    return sum(
        (
            value
            for item, value in chain.allowances
            if item.code in codes
            and item.tfr_relevant
            and (not absence_only or (item.absence_relevant and not item.in_kind))
        ),
        Decimal(0),
    )
