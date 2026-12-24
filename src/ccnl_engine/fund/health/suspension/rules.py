"""Funds whose contribution an unpaid leave suspends.

Fondo Est, Regolamento delle attività art. 3: "Di norma nei periodi di
aspettativa non retribuita o di applicazione degli ammortizzatori sociali
l'Azienda non ha l'obbligo della contribuzione al Fondo Est, salvo che
l'azienda medesima, per accordo sindacale o per sua scelta, non prosegua i
versamenti [...] facendosi carico del relativo onere".  The share of the
worker is suspended too (FAQ of the fund, "va sospeso sia il contributo
ordinario che quello a carico dipendente").  A month of a vertical part time
not worked is no such leave: the same fund is owed for it.

Fondo Fontur, Regolamento art. 4 c. 4, has the same words for the firm.  Its
worker's share is withheld "mensilmente dalla retribuzione" (art. 3 c. 3.1), so
a month without pay withholds none.

ASTER (Confesercenti), FAQ of the fund: "il Regolamento dell'Ente prevede che
in tali periodi (salvo diverso accordo fra datore di lavoro e lavoratore) il
pagamento del contributo viene sospeso".

The quota una tantum of the enrolment is no such contribution: a month of
hiring wholly in an unpaid leave still charges it.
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
from ccnl_engine.fund.health.enrolment.rules import (
    enrolment_fee,
    first_enrolment_notice,
    paid_by_employer,
)
from ccnl_engine.fund.health.models import FundAmount

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

__all__ = ["SUSPENDED", "suspend", "suspension_notice"]

#: Code of the notice of the funds an unpaid leave suspends.
SUSPENDED = "contractual_fund_suspended_in_unpaid_leave"
#: A fund left with its enrolment fee: an employer share of zero, no other.
_NO_SHARES: dict[str, FundAmount | None] = {
    "employer": FundAmount.model_validate({
        "monthly": {
            "periods": [{"valid_from": "1900-01-01", "valid_until": None, "value": "0"}]
        }
    }),
    "employee": None,
    "reduced_employer": None,
    "reduced_employee": None,
    "alternative": None,
}


def suspend(
    ctx: RunContext, funds: tuple[ContractualFund, ...], *, unpaid_leave: bool
) -> tuple[tuple[ContractualFund, ...], tuple[CalculationIssue, ...]]:
    """Split off the funds of a run whose contribution is suspended.

    Returns:
        The ``funds`` still owed and the notices of the others: those flagged
        ``suspended_in_unpaid_leave`` when the month is wholly in an
        ``unpaid_leave``, none otherwise.  A suspended fund the employer pays
        stays among the owed with its enrolment fee alone, when one is due.
    """
    if not unpaid_leave:
        return funds, ()
    held = tuple(f for f in funds if f.suspended_in_unpaid_leave)
    owed = tuple(f for f in funds if not f.suspended_in_unpaid_leave)
    charged = tuple(
        f for f in held if paid_by_employer(f, ctx) and enrolment_fee(f, ctx)
    )
    fees = tuple(f.model_copy(update=_NO_SHARES) for f in charged)
    return (*owed, *fees), (
        *suspension_notice(held, ctx.contract.tctx.competence),
        *first_enrolment_notice(tuple(f for f in held if f not in charged), ctx),
    )


def _monthly(fund: ContractualFund, day: date) -> Decimal:
    """Add up the two fixed shares.

    Returns:
        The amount of a month on ``day``, a twelfth of a yearly share.
    """
    total = Decimal(0)
    for share in (s for s in (fund.employer, fund.employee) if s is not None):
        if share.monthly is not None:
            total += share.monthly.value_at(day)
        if share.annual is not None:
            total += share.annual.value_at(day) / 12
    return total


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
