"""The pay of an injury whose indemnity INAIL refuses.

INAIL then pays nothing.  The employer keeps the days of the injury and of the
waiting period and its own part of the top-up, measured as if INAIL had paid: it
does not take on the share of the insurer.  A CCNL may owe the top-up only for
the days INAIL pays (Distribuzione cooperativa art. 166 c. 1, which extends art.
164 c. 5 to the injuries: "l'integrazione a carico della cooperativa non è dovuta
per i giorni in cui l'INPS non corrisponda, per qualsiasi motivo, l'indennità").
An absence INPS then takes as an illness is a ``SicknessEpisode``, not an injury.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import InsuredPay

__all__ = ["injury_cover", "refusal_issues", "refused_pay"]

_ZERO = Decimal(0)


def refused_pay(
    pay: InsuredPay, rules: InjuryRules | None, event: WorkInjuryEvent
) -> InsuredPay:
    """Return ``pay`` without what INAIL does not pay.

    Returns:
        ``pay`` itself unless ``event.inail_recognized`` is ``False``; then with
        no indemnity, and no top-up when the CCNL ties it to the indemnity.
    """
    if event.inail_recognized is not False:
        return pay
    pay = replace(pay, indemnity=_ZERO, advanced_part=None)
    if rules is None or not rules.integration_follows_indemnity:
        return pay
    return replace(pay, integration=_ZERO, topped_up=frozenset())


def injury_cover(pay: InsuredPay, event: WorkInjuryEvent) -> DayCover:
    """Return who pays the days of the injury in the run.

    The waiting days the employer pays do not make the refused ones paid: the
    INPS minimum of a day is not due on a day without pay.

    Returns:
        Nobody for a refused injury with a day past the waiting period the
        employer pays nothing for, as for an illness INPS refuses; else
        :func:`.day_cover`.
    """
    refused = event.inail_recognized is False
    unpaid = pay.days > len(pay.topped_up) or (pay.days > 0 and not pay.integration)
    return DayCover.NOBODY if refused and unpaid else day_cover(pay)


def refusal_issues(event: WorkInjuryEvent) -> tuple[CalculationIssue, ...]:
    """Return the notice that the absence may be an illness for INPS.

    Returns:
        A provisional notice that does not block the payment, for an injury
        INAIL refuses; nothing for any other.
    """
    if event.inail_recognized is not False:
        return ()
    return (
        CalculationIssue(
            code="injury_refused_by_inail",
            capability="workplace_injury",
            fact="inail_recognized",
            message=(
                "INAIL refuses the injury: no indemnity is counted. If INPS takes "
                "the absence as an illness, state it as a SicknessEpisode in place "
                "of the WorkInjuryEvent"
            ),
            status=CalculationStatus.PROVISIONAL,
            blocks=False,
        ),
    )
