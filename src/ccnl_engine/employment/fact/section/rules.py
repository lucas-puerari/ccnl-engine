"""The notice of an employer that does not say its section of the CCNL.

Chimica affini PMI holds the rules of the Chimica and sends the tanneries, for some of
them, to a text that is not held.  A tannery that states no sector is paid as Chimica:
the run says so, and an employer that states its sector does not see it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["main_subsector_issue"]


def main_subsector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a run priced as the main sub-sector of the CCNL.

    Returns:
        A notice that does not stop the payment, naming the field to state and
        what the other sub-sectors have elsewhere; ``None`` when the employer
        states its sub-sector or the CCNL names no main one.
    """
    main = ctx.contract.ccnl.meta.main_subsector
    if main is None or ctx.request.employer.subsector is not None:
        return None
    names = "; ".join(f"{code}: {text}" for code, text in main.elsewhere.items())
    return CalculationIssue(
        code="subsector_default",
        capability="base_salary",
        message=(
            f"the employer states no sub-sector and is priced as {main.code!r}, which "
            f"is wrong for the ones with rules in a text that is not held ({names}): "
            "an employer of one of them has to state it in EmployerProfile.subsector; "
            f"one of the {main.code} states {main.code!r}"
        ),
        status=CalculationStatus.FINAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
