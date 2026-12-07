"""Post the percentages of the absence days into the effect of their event.

Each amount is an ``hourly_percentage_earning`` in the bases its policy
names (TFR only for a ``tfr_relevant`` clause); one settled with the Cassa
Edile also withholds its ``accrual`` from the net pay as an
``employee_withholding_item`` (the Allegato on the withholdings).  Each
amount records a decision of the capability of the event.  A pay period
without any hour worked records :data:`NO_WORK_LIMITATION`: the Allegato
(point 4) takes the real withholdings out of the accrual there, which the
engine does not attribute.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.hourly.absence.rules import absence_amounts
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.event.handlers import _treatment_deltas
from ccnl_engine.ledger.models import AccountKind, PostingIntent
from ccnl_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    HourlyPercentageEarning,
)
from ccnl_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.hourly.absence.rules import (
        AbsenceAmount,
        AbsenceTerms,
        Kind,
    )
    from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx
    from ccnl_engine.pay_item.facade import PayItem

__all__ = ["ACCRUED_ON_ABSENCE", "NO_WORK_LIMITATION", "post_absence"]

#: Engine limitation of an accrual netted by the convention in a pay period
#: without any hour worked, which the Allegato excludes from it (point 4).
NO_WORK_LIMITATION = "cassa_edile_net_without_work"
#: Reason of the decision of a percentage on the absence days.
ACCRUED_ON_ABSENCE = "hourly_percentage_on_absence"
_ZERO = Decimal(0)
_ONE = Decimal(1)
_EARNING = "hourly_percentage_earning"
_WITHHELD = "employee_withholding_item"
_CAPABILITY = {"sickness": "sickness", "injury": "workplace_injury"}


def _decision(
    amount: AbsenceAmount, terms: AbsenceTerms, kind: Kind
) -> CalculationDecision:
    """Return the decision of one amount.

    Returns:
        A final decision of the event's capability with the band, hours,
        base, rates and accrual.
    """
    clause = amount.percentage
    inputs: dict[str, Decimal | str] = {
        "band": str(amount.band),
        "hours": amount.hours,
        "base": amount.base,
        "rate": amount.rate,
    }
    if amount.net_rate is not None:
        inputs |= {"net_rate": amount.net_rate, "accrual": amount.accrual}
    return CalculationDecision(
        capability=_CAPABILITY[kind],
        status=CalculationStatus.FINAL,
        reason_code=ACCRUED_ON_ABSENCE,
        rule=f"{terms.rule}:hourly_pay.percentages[{clause.code}].absence",
        rule_version=terms.rule_version,
        inputs=inputs,
        source=amount.clause.provenance.location,
        amount=amount.amount,
    )


def post_absence(
    effect: EventEffect,
    terms: AbsenceTerms | None,
    kind: Kind,
    days: tuple[tuple[date, int], ...],
    length: int | None,
    ctx: _EventHandlerCtx,
) -> None:
    """Add the percentages of the absence ``days`` of an event to its effect.

    Args:
        effect: Effect of the event, extended in place with the items,
            intents, base deltas and decisions.
        terms: The terms of the run, ``None`` when no percentage applies.
        kind: Whether the event is a sickness or an injury.
        days: Each absence day of the run with its index in the absence.
        length: Days of the illness, its relapses counted; ``None``
            for an injury.
        ctx: Context of the event.
    """
    amounts = absence_amounts(terms, kind, days, length)
    if terms is None or not amounts:
        return
    if not terms.worked and any(a.net_rate is not None for a in amounts):
        effect.limitations = (*effect.limitations, NO_WORK_LIMITATION)
    earning = _require_resolution(ctx.resolver, _EARNING, ctx.context)
    withheld = _require_resolution(ctx.resolver, _WITHHELD, ctx.context)
    treatment = _treatment_from_resolution(earning)
    for amount in amounts:
        clause = amount.percentage
        item_id = f"{ctx.evt_id}_{clause.code.lower()}_{kind}{amount.band}"
        items: list[PayItem] = [
            HourlyPercentageEarning(
                item_id=item_id,
                competence_period=ctx.cp,
                payment_date=ctx.payment_date,
                quantity=amount.hours,
                amount=amount.amount,
                source=(
                    f"{clause.description}, {kind}: {amount.rate} of {amount.base}"
                ),
            )
        ]
        intents = [
            PostingIntent(
                entry_id=f"cash_{item_id}",
                source_item_id=item_id,
                pay_item_kind=_EARNING,
                account=AccountKind.CASH_EARNINGS,
                amount=amount.amount,
                policy_decision_id=earning.policy_id,
            )
        ]
        if amount.accrual > _ZERO:
            accrual_id = f"{item_id}_accrual"
            items.append(
                EmployeeWithholdingItem(
                    item_id=accrual_id,
                    competence_period=ctx.cp,
                    payment_date=ctx.payment_date,
                    quantity=_ONE,
                    amount=amount.accrual,
                    source=(
                        f"Cassa Edile accrual, {kind}: "
                        f"{amount.net_rate} of {amount.base}"
                    ),
                )
            )
            intents.append(
                PostingIntent(
                    entry_id=f"withheld_{accrual_id}",
                    source_item_id=accrual_id,
                    pay_item_kind=_WITHHELD,
                    account=AccountKind.BILATERAL_FUND_EMPLOYEE,
                    amount=amount.accrual,
                    policy_decision_id=withheld.policy_id,
                )
            )
        effect.items.extend(items)
        effect.intents.extend(intents)
        inps, tfr, irpef = _treatment_deltas(treatment, amount.amount)
        effect.inps_delta += inps
        effect.tfr_delta += tfr if clause.tfr_relevant else _ZERO
        effect.irpef_delta += irpef
        effect.decisions.append(_decision(amount, terms, kind))
