"""The TFR a run leaves with the employer, for the closing state."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.services import _sum_ledger

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.ledger.models import LedgerEntry

__all__ = ["held_tfr"]


def held_tfr(entries: tuple[LedgerEntry, ...]) -> Decimal:
    """Return the TFR the run accrued with the employer.

    Returns:
        The quota posted to the company accrual and to the Fondo Tesoreria
        INPS, the two parts of the fund
        (:class:`~ccnl_engine.severance.provision.models.TfrFundBalance`);
        the TFR paid to a pension fund is left out.
    """
    return _sum_ledger(entries, AccountKind.TFR_ACCRUAL) + _sum_ledger(
        entries, AccountKind.TFR_TREASURY_FUND
    )
