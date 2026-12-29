"""Who pays the days of an insured leave: the insurer, the employer or nobody."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.payer.models import DayCover

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import InsuredPay

__all__ = ["day_cover"]


def day_cover(pay: InsuredPay) -> DayCover:
    """Return who pays the days of an insured leave.

    Returns:
        The insurer when it pays anything, whoever hands it to the worker;
        the employer when it pays something back, or when no pay is taken
        off; else nobody.
    """
    if pay.indemnity > 0:
        return DayCover.INSURER
    paid = pay.integration + pay.carenza > 0 or pay.deduction <= 0
    return DayCover.EMPLOYER if paid else DayCover.NOBODY
