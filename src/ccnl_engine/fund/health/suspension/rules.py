"""Funds whose contribution an unpaid leave suspends.

Fondo Est, Regolamento delle attività art. 3: "Di norma nei periodi di
aspettativa non retribuita o di applicazione degli ammortizzatori sociali
l'Azienda non ha l'obbligo della contribuzione al Fondo Est, salvo che
l'azienda medesima, per accordo sindacale o per sua scelta, non prosegua i
versamenti [...] facendosi carico del relativo onere".  The share of the
worker is suspended too (FAQ of the fund, "va sospeso sia il contributo
ordinario che quello a carico dipendente").  A month of a vertical part time
not worked is no such leave: the same fund is owed for it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.fund.health.default import CAPABILITY

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

__all__ = ["SUSPENDED", "suspend", "suspension_notice"]

#: Code of the notice of the funds an unpaid leave suspends.
SUSPENDED = "contractual_fund_suspended_in_unpaid_leave"


def suspend(
    ctx: RunContext, funds: tuple[ContractualFund, ...], *, unpaid_leave: bool
) -> tuple[tuple[ContractualFund, ...], tuple[CalculationIssue, ...]]:
    """Split off the funds of a run whose contribution is suspended.

    Returns:
        The ``funds`` still owed and the notice of the others: those flagged
        ``suspended_in_unpaid_leave`` when the month is wholly in an
        ``unpaid_leave``, none otherwise.
    """
    if not unpaid_leave:
        return funds, ()
    held = tuple(f for f in funds if f.suspended_in_unpaid_leave)
    owed = tuple(f for f in funds if not f.suspended_in_unpaid_leave)
    return owed, suspension_notice(held, ctx.contract.tctx.competence)


def _monthly(fund: ContractualFund, day: date) -> Decimal:
    shares = (s.monthly for s in (fund.employer, fund.employee) if s is not None)
    return sum((s.value_at(day) for s in shares if s is not None), Decimal(0))


def suspension_notice(
    funds: tuple[ContractualFund, ...], day: date
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the suspended ``funds``.

    Returns:
        A provisional, non-blocking notice with what an employer that goes on
        paying on ``day`` bears a month; nothing without suspended funds.
    """
    if not funds:
        return ()
    named = ", ".join(f"{f.code} ({_monthly(f, day):.2f} EUR a month)" for f in funds)
    return (
        CalculationIssue(
            code=SUSPENDED,
            message=(
                "the whole month is in an unpaid leave, which suspends the "
                f"contribution to {named}: no share is posted. Read as such: "
                "an absence no pay is due for, a parental leave, with the INPS "
                "indemnity too, and a sickness past the comporto; not a "
                "disciplinary suspension, a strike, a sickness within the "
                "comporto or a maternity leave. An employer that goes on "
                "paying, by its choice or by a union agreement, bears the "
                "whole amount: add it as an employer cost"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            capability=CAPABILITY,
            blocks=False,
        ),
    )
