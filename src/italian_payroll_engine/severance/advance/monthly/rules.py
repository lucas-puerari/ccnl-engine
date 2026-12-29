"""The TFR of the month paid with the pay to a seasonal fixed-term worker.

Operai agricoli, Allegato 14 with its authentic interpretation of 28 May 2026:
"il TFR può essere anticipato e corrisposto mensilmente per tutti gli operai a
tempo determinato che svolgono attività di carattere stagionale".  The employer
says so with a ``TfrAdvanceEvent`` that states no amount: the run pays its quota.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.severance.advance.inputs import FEATURE, TfrAdvanceEvent
from italian_payroll_engine.severance.advance.notice.rules import advance_notice

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["check_month_quota", "month_quota_clause", "pays_month_quota"]

_FIELD = "TfrAdvanceEvent.amount"


def pays_month_quota(events: Iterable[object]) -> bool:
    """Whether the run pays its own TFR quota with the pay.

    Returns:
        ``True`` with a ``TfrAdvanceEvent`` that states no amount.
    """
    return any(isinstance(e, TfrAdvanceEvent) and e.amount is None for e in events)


def month_quota_clause(ctx: RunContext) -> RuleProvenance | None:
    """Return the clause of the CCNL that lets the month pay its TFR.

    Returns:
        ``work_rules.monthly_tfr``; ``None`` without one.
    """
    rules = ctx.contract.ccnl.work_rules
    return None if rules is None else rules.monthly_tfr


def check_month_quota(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Check that the worker may be paid the TFR with the month.

    Returns:
        A notice when the contract is not stated seasonal
        (``FixedTerm.naspi_exclusion``); empty otherwise.

    Raises:
        InvalidInputError: When the CCNL has no such clause or the worker is
            not a fixed-term one.
    """
    contract = ctx.request.contract_type
    if month_quota_clause(ctx) is None or not isinstance(contract, FixedTerm):
        msg = (
            "a TfrAdvanceEvent without an amount pays the TFR of the month, which "
            "needs a clause of the CCNL (work_rules.monthly_tfr) and a fixed-term "
            "worker: state the amount of the advance"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
    if contract.naspi_exclusion is NaspiExclusion.SEASONAL:
        return ()
    return (
        advance_notice(
            "tfr_monthly_seasonal_only",
            "the TFR of the month is paid with the pay: the CCNL allows it for a "
            "seasonal activity, which FixedTerm.naspi_exclusion does not state; the "
            "TFR of any other worker is accrued",
        ),
    )
