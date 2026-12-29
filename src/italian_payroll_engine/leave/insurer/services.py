"""The ferie INAIL already paid, withheld as they are taken.

The INAIL base holds the ferie of the worker.  Autoscuole art. 23 D c. 5 (p.
25): "ove trattasi di indennità INAIL anche quella afferente le ferie, sarà
trattenuta dall'azienda all'atto del loro pagamento e/o fruizione".  The run
of the injury records that part in the leave account
(:attr:`LeaveAccount.insurer_ferie`).  The text does not say which days of
ferie hold it: each day taken withholds an equal share of the days left, so
that the last day, or the end of the employment, withholds what remains.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.extra_month.insurer.results import (
    WithheldRatei,
    withholding,
)
from italian_payroll_engine.leave.inputs import ferie_days_taken
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["WithheldFerie", "withheld_ferie"]

_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_UNKNOWN = CalculationIssue(
    code="insurer_ferie_unknown",
    message=(
        "The CCNL withholds from the ferie taken the part of an INAIL "
        "indemnity already paid for them, and the opening state does not know "
        "it: nothing is withheld. It does not matter without a work injury in "
        "the months before; else state OpeningBalances.insurer_ferie."
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="insurer_ferie",
    capability="workplace_injury",
    blocks=False,
)


@dataclass(frozen=True)
class WithheldFerie:
    """What the run withholds of the ferie, and what the account keeps."""

    kept: Decimal | None
    withheld: WithheldRatei = field(default_factory=WithheldRatei)

    @property
    def items(self) -> tuple[PayItem, ...]:
        """The deduction, if any."""
        return self.withheld.items

    @property
    def entries(self) -> tuple[LedgerEntry, ...]:
        """The entry of the deduction, if any."""
        return self.withheld.entries

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` less the amount, with the account updated.

        Returns:
            A copy of ``totals``, whose leave account keeps what is left.
        """
        leave = totals.leave
        kept = None if leave is None else replace(leave, insurer_ferie=self.kept)
        return replace(self.withheld.added_to(totals), leave=kept)


def _withholds(ccnl: CCNL) -> bool:
    work = ccnl.work_rules
    insured = None if work is None else work.insured_absence
    injury = None if insured is None else insured.injury
    return injury is not None and injury.extra_months_withheld


def _due(kept: Decimal, taken: Decimal, account: LeaveAccount) -> Decimal:
    """Return the part of ``kept`` the ferie ``taken`` in the run hold.

    Returns:
        ``taken`` over the days left before them, never more than all.
    """
    left = sum(
        (
            b.residual_twelfths
            for b in account.balances
            if b.bucket is LeaveBucket.FERIE
        ),
        _ZERO,
    )
    days = left / _TWELVE + taken
    return kept if days <= taken else money(kept * taken / days)


def withheld_ferie(
    ctx: RunContext, ratei: Decimal, account: LeaveAccount
) -> WithheldFerie:
    """Withhold the part of the ferie of the run INAIL already paid.

    Args:
        ctx: The run.
        ratei: The part of the INAIL indemnity of the run for the ferie.
        account: The leave account after the run.

    Returns:
        At the end of the employment all that is kept; else the share of the
        ferie taken; a notice when the part before the run is not known.
        A CCNL without the clause has no such part: ``None`` and no notice,
        the same account an import gives.
    """
    kept = ctx.opening.accrual.leave.insurer_ferie
    if not _withholds(ctx.contract.ccnl):
        return WithheldFerie(kept or None)
    taken = ferie_days_taken(ctx.request.events)
    closes = ctx.closes_employment
    if kept is None:
        known = not (taken or closes)
        return WithheldFerie(
            None, WithheldRatei() if known else WithheldRatei(issues=(_UNKNOWN,))
        )
    total = kept + ratei
    due = total if closes else _due(total, taken, account) if taken else _ZERO
    if not due:
        return WithheldFerie(total)
    withheld = withholding(
        ctx,
        "insurer_ferie",
        due,
        "ferie already in the INAIL indemnity",
        "work_rules.insured_absence.injury.extra_months_withheld",
    )
    return WithheldFerie(total - due, withheld)
