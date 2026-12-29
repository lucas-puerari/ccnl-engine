"""The recovery of a sum the employer advanced or lent to the worker.

Turismo art. 172 c. 3: an INAIL advance the institute does not refund "sarà
detratta dalla retribuzione, ratealmente", and c. 4, when the employment ends
first, "i restanti importi da recuperare saranno trattenuti, complessivamente,
dalle competenze di fine rapporto"; Pubblici esercizi art. 193 cc. 3-4 is the
same.  Terme art. 66: a loan is repaid "con ritenute per ogni periodo di paga
normalmente corrispondenti al 10% del prestito stesso".

It is a set-off between the employer and the worker that a contract provides
for (art. 1252 c.c.), not a credit of a third party: the limits of art. 545
c.p.c. and of DPR 180/1950 do not measure it and it takes nothing from what a
garnishment or an assignment may reach.  The run takes it after them, from
the net pay they leave.  The engine does not judge whether the installment
stated is within what the parties may agree.  It gives back no tax and no
contribution: an advance that was taxed when paid is settled apart.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.personal_withholding.inputs import PersonalWithholdingKind
from italian_payroll_engine.personal_withholding.limit.rules import SET_OFF
from italian_payroll_engine.personal_withholding.rules import Withheld

if TYPE_CHECKING:
    from italian_payroll_engine.personal_withholding.inputs import PersonalWithholding

__all__ = ["advance_withheld", "is_advance", "settled_whole"]

_ZERO = Decimal(0)


def is_advance(withholding: PersonalWithholding) -> bool:
    """Return whether the employer recovers an advance of its own.

    Returns:
        ``True`` for the kind ``employer_advance``.
    """
    return withholding.kind is PersonalWithholdingKind.EMPLOYER_ADVANCE


def settled_whole(withholding: PersonalWithholding, *, final: bool) -> bool:
    """Return whether the run withholds all that is left of an advance.

    Returns:
        ``True`` on the last run of the employment, when the caller states
        that the end makes the whole of it due.
    """
    return final and withholding.whole_at_end is True


def advance_withheld(
    withholding: PersonalWithholding,
    residual: Decimal,
    left: Decimal,
    tfr_net: Decimal,
    *,
    final: bool,
) -> Withheld:
    """Return what the run withholds of an advance.

    Args:
        withholding: The advance, with its installment.
        residual: What is left to recover.
        left: Net pay the earlier withholdings of the run leave.
        tfr_net: Net TFR the run settles, part of the "competenze di fine
            rapporto".
        final: Whether the run is the last one of the employment.

    Returns:
        The installment, within the residual and the net left; all that is
        left, within the net and the TFR, when the end makes it due.
    """
    if settled_whole(withholding, final=final):
        limit = max(_ZERO, left + tfr_net)
        return Withheld(min(residual, limit), limit, SET_OFF)
    limit = max(_ZERO, left)
    installment = withholding.installment or residual
    return Withheld(min(installment, residual, limit), limit, SET_OFF)
