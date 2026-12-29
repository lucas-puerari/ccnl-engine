"""Derive calendar-day notice from the dates agreed for a fixed term."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.fixed_term.ratio.models import (
    ContractNoticeRatio,
)
from italian_payroll_engine.termination.notice.types import NoticeStart


def contract_band(
    band: NoticeBand,
    rule: ContractNoticeRatio,
    first: date,
    last: date,
    cause: TerminationCause,
) -> NoticeBand | None:
    """Return the derived notice, or none for invalid contract dates.

    A partial block counts as a day in the worker's favour when owed by the
    employer; the worker's debt counts only completed blocks. Resignation
    halves the capped length, rounding up.

    Returns:
        A band in calendar days, or ``None`` for invalid dates or no days.
    """
    length = (last - first).days + 1
    if length <= 0:
        return None
    blocks = (length + rule.contract_days - 1) // rule.contract_days
    if cause is TerminationCause.RESIGNATION:
        blocks = length // rule.contract_days
    days = min(blocks, rule.maximum_days)
    if cause is TerminationCause.RESIGNATION:
        days = (days + rule.resignation_divisor - 1) // rule.resignation_divisor
    if not days:
        return None
    return band.model_copy(
        update={
            "months": 0,
            "days": days,
            "indemnity_months": None,
            "starts": NoticeStart.DAY_AFTER,
        }
    )
