"""Which absences of a run are the sickness of the child of a public employee."""

from __future__ import annotations

from typing import TYPE_CHECKING, TypeGuard

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.agreement.types import TaxSector

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

__all__ = ["other_absence"]


def other_absence(event: object, ccnl: CCNL | None) -> TypeGuard[AbsenceEvent]:
    """Whether ``event`` is an absence the pay of the month settles.

    Args:
        event: An event of the run.
        ccnl: The CCNL of the run.

    Returns:
        False for the sickness of the child of a public employee: the clause of
        its agreement pays the days or leaves them out, whatever the CCNL says
        of an unpaid absence.
    """
    if not isinstance(event, AbsenceEvent):
        return False
    public = ccnl is not None and (
        ccnl.meta.tax_sector is TaxSector.PUBBLICA_AMMINISTRAZIONE
    )
    child = event.reason == PublicLeave.CHILD_SICKNESS and event.hourly_rate is None
    return not (public and child)
