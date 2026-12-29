"""Missing amounts and unpaid rests of the personal withholdings of a run."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.personal_withholding.advance.rules import is_advance
from italian_payroll_engine.personal_withholding.inputs import (
    FEATURE,
    INSTALLMENT_KINDS,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.personal_withholding.inputs import PersonalWithholding

__all__ = ["UNASSIGNED", "residual_issue", "unassigned_issue"]

#: Issue of two garnishments of one kind without their assigned amounts.
UNASSIGNED = "personal_withholding_unassigned"


def unassigned_issue(active: list[PersonalWithholding]) -> CalculationIssue | None:
    """Report two garnishments of one kind without their assigned amounts.

    Art. 553 c.p.c.: the ordinanze di assegnazione set what each takes.

    Returns:
        A missing-fact issue when such a pair lacks an amount, else None.
    """
    kinds = [w.kind for w in active if w.kind not in INSTALLMENT_KINDS]
    shared = {k for k in kinds if kinds.count(k) > 1}
    if not any(w.kind in shared and w.installment is None for w in active):
        return None
    return CalculationIssue(
        code=UNASSIGNED,
        capability=FEATURE,
        message="personal_withholdings: state the installment the ordinanza "
        "di assegnazione sets for each garnishment of one kind (art. 553 c.p.c.)",
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.FACT,
        fact="installment",
    )


def _creditor_issue(
    withholding: PersonalWithholding, residual: Decimal, tfr_net: Decimal
) -> CalculationIssue:
    return CalculationIssue(
        code="personal_withholding_residual",
        capability=FEATURE,
        message=(
            f"personal_withholdings: {residual} of the {withholding.kind.value} "
            f"{withholding.withholding_id} is still due at the end of the "
            f"employment.  The run settles {tfr_net} of TFR net of its tax, "
            "which the engine does not withhold: art. 545 c. 4 c.p.c. extends "
            "a garnishment to the indemnities due because of the dismissal, "
            "and art. 55 c. 2 and 43 c. 3 DPR 180/1950 retain them up to the "
            "whole residual of a salary assignment; tell the creditor and "
            "settle the TFR share outside the engine"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
    )


def _advance_issue(
    withholding: PersonalWithholding, residual: Decimal
) -> CalculationIssue:
    unstated = withholding.whole_at_end is None
    why = (
        "state PersonalWithholding.whole_at_end True if the CCNL or the "
        "agreement makes the whole of it due at the end (Turismo art. 172 c. 4)"
        if unstated
        else "recover it outside the payroll"
    )
    return CalculationIssue(
        code="employer_advance_residual",
        capability=FEATURE,
        message=(
            f"{residual} of the advance {withholding.withholding_id} is not "
            f"recovered at the end of the employment: {why}"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT if unstated else IssueCause.RULE,
        fact="whole_at_end" if unstated else None,
    )


def residual_issue(
    withholding: PersonalWithholding, residual: Decimal, tfr_net: Decimal
) -> CalculationIssue:
    """Return the issue of what the last run leaves due of ``withholding``.

    Returns:
        A provisional issue: ``employer_advance_residual`` for an advance of
        the employer, naming ``whole_at_end`` when it is not stated;
        ``personal_withholding_residual`` for another creditor.
    """
    if is_advance(withholding):
        return _advance_issue(withholding, residual)
    return _creditor_issue(withholding, residual, tfr_net)
