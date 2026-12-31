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

A welfare amount of the year is not suspended.  Each CCNL that gives one
leaves out who is on leave for a whole period: "Sono esclusi i lavoratori in
aspettativa non retribuita né indennizzata nel periodo 1° giugno-31 dicembre di
ciascun anno" (Federmeccanica art. 17; Confapi art. 52, Unimatica art. 10 bis: the
year).  The run of one month cannot tell how long the leave lasts: the amount
stays, with a notice.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.fund.health.default.policies import CAPABILITY
from italian_payroll_engine.fund.health.enrolment.rules import (
    enrolment_fee,
    first_enrolment_notice,
    paid_by_employer,
)
from italian_payroll_engine.fund.health.models import FundAmount

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["SUSPENDED", "WELFARE_IN_LEAVE", "suspend", "suspension_notice"]

#: Code of the notice of the funds an unpaid leave suspends.
SUSPENDED = "contractual_fund_suspended_in_unpaid_leave"
#: Code of the notice of a welfare amount charged in an unpaid leave.
WELFARE_IN_LEAVE = "welfare_charged_in_unpaid_leave"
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
        stays among the owed with its enrolment fee alone, when one is due; a
        welfare amount stays whole, with its own notice.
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
        *_welfare_notice(tuple(f for f in owed if f.welfare)),
    )


def _welfare_notice(funds: tuple[ContractualFund, ...]) -> tuple[CalculationIssue, ...]:
    """Return the notice of the welfare ``funds`` charged in an unpaid leave.

    Returns:
        A provisional, non-blocking notice with the leave that takes the right
        away and how to leave the amount out; nothing without such funds.
    """
    if not funds:
        return ()
    named = ", ".join(f.code for f in funds)
    return (
        CalculationIssue(
            code=WELFARE_IN_LEAVE,
            message=(
                f"{named} is charged and the whole month is in an unpaid leave: "
                "it is not due if the leave, neither paid nor indemnified, lasts "
                "the whole period of the clause, which ends on 31 December. In "
                "that case name it in Employment.funds_paid_this_year, and the "
                "run leaves it out. A leave with an indemnity, as a parental "
                "leave paid by INPS, keeps the right"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability=CAPABILITY,
            blocks=False,
        ),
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
