"""Mature the ratei, the ferie and the permits on the hours of the month.

Logistica, cooperative section art. 61 c. 1 (p. 98): "le ferie e gli istituti
differiti relativi a permessi, ROL, ex festività retribuite, 13ª mensilità, 14ª
mensilità, TFR, matureranno per ogni ora comunque giustificata".  The hours of a
week are spread evenly from Monday to Friday; an absence justified by the law or
the CCNL matures, so only the days that state otherwise are left out.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.leave.types import MonthCredit

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["hourly_leave", "ratei_update"]

_FROM = date(2025, 1, 1)


def ratei_update(
    general: ExtraMonthAccrualRule | None, clause: RuleProvenance | None
) -> dict[str, object]:
    """Return the change of the CCNL parameters for ratei that mature by the hour.

    Returns:
        The rule of the 13th and 14th on the share of the days from Monday to
        Friday, from 1 January 2025, the months before on ``general``; empty
        without the ``clause``.
    """
    if clause is None:
        return {}
    rule = ExtraMonthAccrualRule(
        comparison=AccrualComparison.WEEKDAYS_SHARE,
        provenance=clause,
        valid_from=_FROM,
        previous=general,
    )
    return {"accrual_rule": rule}


def hourly_leave(
    leave: LeaveRules | None, clause: RuleProvenance | None
) -> LeaveRules | None:
    """Return the leave rules whose ferie and permits mature by the hour.

    Returns:
        ``leave`` with the days from Monday to Friday as the month rule of the
        ferie and of each permit but the patron day, an absence without pay
        maturing them too unless it suspends the accrual; ``leave`` itself
        without the ``clause``.
    """
    if leave is None or clause is None:
        return leave
    credit = {"month_credit": MonthCredit.WEEKDAYS_SHARE}
    every_absence = {
        **credit,
        "absences_by_day": False,
        "parental_leave_unserved": False,
        "unpaid_days_unserved": False,
    }
    ferie = leave.ferie_accrual
    return leave.model_copy(
        update={
            "ferie_accrual": None if ferie is None else ferie.model_copy(update=credit),
            "permits": tuple(
                p if p.patron_day else p.model_copy(update=every_absence)
                for p in leave.permits
            ),
        }
    )
