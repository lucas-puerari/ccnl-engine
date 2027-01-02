"""The top-up of the parental leave, by the parent who takes it.

A CCNL may give the father a month the mother does not have, or at another pay
(Distribuzione cooperativa, "Permessi per paternità": "un ulteriore mese di
astensione facoltativa dal lavoro, retribuito dal datore di lavoro con la stessa
indennità prevista per legge").
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
    from italian_payroll_engine.absence.insured.parental.top_up.rules import (
        ParentalTopUp,
    )

__all__ = ["parent_issues", "top_up_of_parent"]


def top_up_of_parent(
    rules: InsuredAbsenceRules | None, by_father: bool | None
) -> ParentalTopUp | None:
    """Return the top-up of the parent who takes the leave.

    Args:
        rules: The CCNL treatment of the insured absences.
        by_father: Whether the father takes it, ``None`` when not stated.

    Returns:
        The father's own rule for a leave stated as his, where the CCNL has
        one; else the rule of ``parental``.
    """
    if rules is None:
        return None
    own = rules.parental_father if by_father else None
    return rules.parental if own is None else own


def parent_issues(
    rules: InsuredAbsenceRules | None, by_father: bool | None, *, topped_up: bool
) -> tuple[CalculationIssue, ...]:
    """Return the notice that the parent is not stated and changes the top-up.

    Returns:
        A provisional notice that does not block, for a CCNL with a rule of
        the father and a run that tops up some day; nothing otherwise.
    """
    if by_father is not None or not topped_up:
        return ()
    if rules is None or rules.parental_father is None:
        return ()
    return (
        CalculationIssue(
            code="parental_parent_unknown",
            capability="parental_leave",
            fact="taken_by_father",
            message=(
                "the CCNL pays the father another top-up of the parental leave and "
                "the event does not state taken_by_father: the general one is paid"
            ),
            status=CalculationStatus.PROVISIONAL,
            blocks=False,
        ),
    )
