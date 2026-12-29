"""Post the percentages of the absence days into the effect of their event.

Each amount is an ``hourly_percentage_earning`` in the bases its policy names
but the TFR, which takes the whole pay of the hours away (the ``suspension``
domain); one settled with the Cassa Edile also withholds its ``accrual`` from
the net pay as an ``employee_withholding_item`` (the Allegato on the
withholdings). Each amount records a decision of the capability of the event.
In a pay period without any hour worked the conventional net does not apply
(Allegato, point 4): the accrual posted here is replaced, once the
contributions and the IRPEF of the run are known, by the gross percentage less
its real share of them
(:mod:`~italian_payroll_engine.compensation.hourly.absence.services`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hourly.absence.rules import absence_amounts
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.event.handlers import _treatment_deltas
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    HourlyPercentageEarning,
)
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.compensation.hourly.absence.rules import (
        AbsenceAmount,
        AbsenceTerms,
        Kind,
    )
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.pay_item.facade import PayItem

__all__ = ["ACCRUAL_ITEM", "ACCRUED_ON_ABSENCE", "post_absence"]

#: Suffix of the id of the accrual withheld for the earning it follows.
ACCRUAL_SUFFIX = "_accrual"
#: Input of a decision naming the accrual of a run without hours worked.
ACCRUAL_ITEM = "accrual_item"
#: Reason of the decision of a percentage on the absence days.
ACCRUED_ON_ABSENCE = "hourly_percentage_on_absence"
_ZERO = Decimal(0)
_ONE = Decimal(1)
_EARNING = "hourly_percentage_earning"
_WITHHELD = "employee_withholding_item"
_CAPABILITY = {
    "sickness": "sickness",
    "injury": "workplace_injury",
    "maternity": "maternity",
}


def _decision(
    amount: AbsenceAmount, terms: AbsenceTerms, kind: Kind, item_id: str
) -> CalculationDecision:
    """Return the decision of one amount, the earning ``item_id``.

    Returns:
        A final decision of the event's capability with the band, hours,
        base and rate.  An accrual adds its conventional net rate and
        amount in a run with hours worked; in a run without, the id of the
        accrual item (:data:`ACCRUAL_ITEM`), whose real amount the run
        sets once its withholdings are known.
    """
    clause = amount.percentage
    inputs: dict[str, Decimal | str] = {
        "band": str(amount.band),
        "hours": amount.hours,
        "base": amount.base,
        "rate": amount.rate,
    }
    if amount.net_rate is not None and terms.worked:
        inputs |= {"net_rate": amount.net_rate, "accrual": amount.accrual}
    elif amount.accrual > _ZERO:
        inputs[ACCRUAL_ITEM] = f"{item_id}{ACCRUAL_SUFFIX}"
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
    kept: Mapping[date, Decimal] | None = None,
) -> None:
    """Add the percentages of the absence ``days`` of an event to its effect.

    Args:
        effect: Effect of the event, extended in place with the items,
            intents, base deltas and decisions.
        terms: The terms of the run, ``None`` when no percentage applies.
        kind: Whether the event is a sickness, an injury or a maternity leave.
        days: Each absence day of the run with its index in the absence.
        length: Days of the illness, its relapses counted; ``None``
            for another absence.
        ctx: Context of the event.
        kept: Share of a day a missed medical check leaves, by its date.
    """
    amounts = absence_amounts(terms, kind, days, length, kept)
    if terms is None or not amounts:
        return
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
            accrual_id = f"{item_id}{ACCRUAL_SUFFIX}"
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
        inps, _, irpef = _treatment_deltas(treatment, amount.amount)
        effect.inps_delta += inps
        effect.irpef_delta += irpef
        effect.decisions.append(_decision(amount, terms, kind, item_id))
