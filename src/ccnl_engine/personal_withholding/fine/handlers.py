"""Handler of a disciplinary fine: the amount the run withholds.

The law caps a fine at four hours of base pay (art. 7 c. 4 L. 300/1970,
"la multa non può essere disposta per un importo superiore a quattro ore
della retribuzione base"); Commercio art. 242 point 3 repeats it on the
normal pay of art. 210.  The handler values four hours at the CCNL hourly
base and records the fine, the cap and the amount to withhold in a
``disciplinary_fine`` decision; a fine above the cap is withheld up to it,
and a notice reports the rest.  Where the hourly base cannot be derived,
the fine is withheld as stated and a notice says the cap was not checked.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError, MissingRuleError
from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.personal_withholding.fine.inputs import FEATURE

if TYPE_CHECKING:
    from ccnl_engine.personal_withholding.fine.inputs import DisciplinaryFineEvent

__all__ = ["CAP_HOURS", "FINE_WITHHELD", "_handle_disciplinary_fine"]

#: Reason of the decision that withholds the fine.
FINE_WITHHELD = "disciplinary_fine_withheld"
#: Hours of base pay a fine may reach (art. 7 c. 4 L. 300/1970).
CAP_HOURS = Decimal(4)
_SOURCE = "art. 7 c. 4 L. 300/1970"
_FIELD = "DisciplinaryFineEvent.amount"


def _cap(event: DisciplinaryFineEvent, ctx: _EventHandlerCtx) -> Decimal | None:
    """Return four hours at the CCNL hourly base, ``None`` when underived.

    Returns:
        The cap rounded to the cent, or ``None`` when the hourly base of
        the CCNL cannot be derived on the day of the fine.
    """
    try:
        base = ctx.hourly.base(event.event_date, _FIELD, FEATURE)
    except (InvalidInputError, MissingRuleError):
        return None
    return money(CAP_HOURS * base.rate)


def _notice(code: str, message: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability=FEATURE,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _handle_disciplinary_fine(
    event: DisciplinaryFineEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Cap the fine and record the amount to withhold from the net pay.

    Returns:
        No item and no posting: the ``disciplinary_fine`` decision with the
        fine, the cap and the amount withheld, and a notice when the fine
        exceeds the cap or the cap could not be checked.
    """
    cap = _cap(event, ctx)
    withheld = event.amount if cap is None else min(event.amount, cap)
    inputs: dict[str, Decimal] = {"fine": event.amount, "withheld": withheld}
    issues: list[CalculationIssue] = []
    if cap is None:
        issues.append(
            _notice(
                "disciplinary_fine_cap_unchecked",
                f"the CCNL hourly base cannot be derived on {event.event_date}: "
                f"the fine of {event.amount} is withheld as stated, unchecked "
                f"against the cap of four hours of base pay ({_SOURCE})",
            )
        )
    else:
        inputs["cap_hours"] = CAP_HOURS
        inputs["cap"] = cap
        if event.amount > cap:
            issues.append(
                _notice(
                    "disciplinary_fine_above_cap",
                    f"the fine of {event.amount} exceeds four hours of base "
                    f"pay, {cap} ({_SOURCE}): {cap} is withheld and "
                    f"{event.amount - cap} is not",
                )
            )
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=FINE_WITHHELD,
        rule=f"{ctx.hourly.ruleset}:{FEATURE}",
        rule_version=ctx.hourly.version,
        amount=withheld,
        inputs=inputs,
    )
    return EventEffect(decisions=[decision], issues=issues)
