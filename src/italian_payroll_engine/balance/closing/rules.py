"""The TFR a run leaves with the employer and what it settled, for the closing."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.services import _sum_ledger

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.balance.termination.models import TerminationState
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.run.models import PayrollRunId

__all__ = ["held_tfr", "settled"]

#: Pay item of the TFR settlement.
TFR_SETTLEMENT = "tfr_settlement_item"
#: Pay item of the indemnity of a notice not given.
NOTICE_INDEMNITY = "notice_indemnity_item"
#: Pay item of the pay left to the term of a fixed-term contract ended early,
#: paid on the same act as the notice indemnity.
FIXED_TERM_INDEMNITY = "fixed_term_indemnity_item"
#: Pay item of who leaves without notice after a change of ownership.
OWNERSHIP_CHANGE_INDEMNITY = "ownership_change_indemnity_item"


def held_tfr(entries: tuple[LedgerEntry, ...]) -> Decimal:
    """Return the TFR the run accrued with the employer.

    Returns:
        The quota posted to the company accrual and to the Fondo Tesoreria
        INPS, the two parts of the fund
        (:class:`~italian_payroll_engine.severance.provision.models.TfrFundBalance`);
        the TFR paid to a pension fund is left out.
    """
    return _sum_ledger(entries, AccountKind.TFR_ACCRUAL) + _sum_ledger(
        entries, AccountKind.TFR_TREASURY_FUND
    )


def settled(
    state: TerminationState, run_id: PayrollRunId, entries: tuple[LedgerEntry, ...]
) -> TerminationState:
    """Return the termination state after ``run_id`` posted ``entries``.

    Returns:
        ``state`` with ``run_id`` as the run that settled the TFR or paid the
        notice indemnity or survivor balance when it posted one.
    """

    def posted(kind: str) -> bool:
        return any(e.pay_item_kind == kind and e.amount for e in entries)

    return state.after(
        run_id,
        settles_tfr=posted(TFR_SETTLEMENT),
        pays_notice=posted(NOTICE_INDEMNITY)
        or posted(FIXED_TERM_INDEMNITY)
        or posted(OWNERSHIP_CHANGE_INDEMNITY)
        or posted("resignation_indemnity_item"),
        pays_death_month_balance=posted("death_month_balance_item"),
    )
