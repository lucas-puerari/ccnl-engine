"""Apply the closed list of the TFR base of a CCNL to its pay chain."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
    from italian_payroll_engine.severance.base.models import (
        CohortTfrBase,
        ListedTfrBase,
    )

__all__ = [
    "extra_months_outside_tfr",
    "listed_base",
    "seniority_outside_tfr",
    "sunday_holidays_outside_tfr",
    "with_cohort_base",
]

_ZERO, _ONE = Decimal(0), Decimal(1)


def listed_base(ccnl: CCNL) -> ListedTfrBase | None:
    """Return the closed list of the TFR base of a CCNL.

    Returns:
        ``work_rules.tfr_base``; ``None`` without one.
    """
    return None if ccnl.work_rules is None else ccnl.work_rules.tfr_base


def extra_months_outside_tfr(ccnl: CCNL) -> tuple[ExtraMonthKind, ...]:
    """Return the extra months the TFR base leaves out.

    Returns:
        Those the closed list of the CCNL leaves out; none without a list.
    """
    listed = listed_base(ccnl)
    return () if listed is None else listed.extra_months_out


def sunday_holidays_outside_tfr(ccnl: CCNL) -> bool:
    """Return whether the pay of a holiday on a Sunday is out of the TFR base.

    Returns:
        ``True`` only when the closed list of the CCNL says so.
    """
    listed = listed_base(ccnl)
    return listed is not None and not listed.sunday_holidays


def seniority_outside_tfr(
    ccnl: CCNL, level_code: str, seniority: Decimal, as_of: date
) -> Decimal:
    """Return the share of the monthly seniority the TFR base leaves out.

    Args:
        ccnl: The CCNL of the run.
        level_code: The level of the worker, whose step gives the value.
        seniority: The full-time monthly seniority.
        as_of: Day the value of a step is read on.

    Returns:
        The value of the steps left out over ``seniority``, at most 1, so that
        a pay scaled for a part time keeps it; 0 without a list, a seniority
        or a step of the level.
    """
    listed = listed_base(ccnl)
    if listed is None or not seniority:
        return _ZERO
    step = ccnl.parameters.seniority_increments.amount_by_level.get(level_code)
    if step is None:
        return _ZERO
    return min(listed.steps_out * step.value_at(as_of) / seniority, _ONE)


def with_cohort_base(work: CCNLWorkRules, base: CohortTfrBase) -> dict[str, object]:
    """Return the work rules the TFR list of a hire cohort replaces.

    Returns:
        The list, the rule on overtime and premiums and the notice rules with
        the indemnity in or out of the base, as an update of ``work``.
    """
    notice = work.notice
    return {
        "tfr_base": base,
        "supplement_tfr": base.supplement_tfr,
        "notice": None
        if notice is None
        else notice.model_copy(update={"tfr_base": base.notice}),
    }
