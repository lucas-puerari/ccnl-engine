"""A fund the caller states as an event is not paid by the run too.

``BilateralFundEvent.fund`` names the fund of the amounts.  One the run would
pay, of the CCNL or of the provincial table, is left to the event, with its
elemento distinto and the other ways of its group.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.variable_pay.inputs import BilateralFundEvent

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["UNNAMED_FUND", "event_fund_notice", "less_event_funds"]

#: Code of the notice of an event that may repeat a fund the run pays.
UNNAMED_FUND = "bilateral_fund_event_unnamed"

_Funds = tuple["ContractualFund", ...]


def _events(ctx: RunContext) -> tuple[BilateralFundEvent, ...]:
    return tuple(e for e in ctx.request.events if isinstance(e, BilateralFundEvent))


def less_event_funds(ctx: RunContext, funds: _Funds) -> _Funds:
    """Return ``funds`` without those an event of the run states.

    Returns:
        The funds no event names, nor another of the same group.

    Raises:
        MissingRequiredFactError: When an event out of the Cassa Edile share
            (a quota di adesione contrattuale) does not name its fund and the
            run withholds a quota by default: one of the two may be the other.
    """
    events = _events(ctx)
    named = {e.fund for e in events}
    groups = {f.group for f in funds if f.code in named and f.group is not None}
    left = tuple(f for f in funds if f.code not in named and f.group not in groups)
    quotas = [f.code for f in left if f.default_paid and f.employee is not None]
    unnamed = any(e.fund is None and not e.in_cassa_edile_share for e in events)
    if unnamed and quotas and ctx.request.employer.contractual_funds is None:
        msg = (
            f"the run withholds {', '.join(quotas)} by default and an event states "
            "a sum out of the Cassa Edile share without its fund: name it in "
            f"BilateralFundEvent.fund ({quotas[0]!r} to pay the stated amount in "
            "its place, a code of your own for another quota)"
        )
        raise MissingRequiredFactError(msg, feature="bilateral_fund")
    return left


def event_fund_notice(ctx: RunContext, paid: _Funds) -> tuple[CalculationIssue, ...]:
    """Return the notice of an event without a fund beside the funds paid.

    Returns:
        A provisional, non-blocking notice naming the funds the run pays when
        an event does not say which fund it is of; nothing otherwise.
    """
    if not paid or all(e.fund is not None for e in _events(ctx)):
        return ()
    return (
        CalculationIssue(
            code=UNNAMED_FUND,
            message=(
                "a BilateralFundEvent does not name its fund and the run pays "
                f"{', '.join(f.code for f in paid)} by itself: a contribution to "
                "one of them is charged twice; name it in BilateralFundEvent.fund "
                "to pay the stated amount alone (an amount due on top needs no name)"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="contractual_funds",
            blocks=False,
        ),
    )
