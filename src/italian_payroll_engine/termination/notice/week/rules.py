"""The notice on a week not stated, for a band in working days."""

from __future__ import annotations

from typing import TYPE_CHECKING

<<<<<<< HEAD
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.termination.notice.band.services import NOTICE
=======
from italian_payroll_engine.termination.notice.selection import NOTICE
from italian_payroll_engine.working_time.week.assumed.policies import assumed_week_issue
>>>>>>> origin/main

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.termination.notice.band.models import NoticeBand
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["week_issues"]


def week_issues(band: NoticeBand, terms: NoticeTerms) -> tuple[CalculationIssue, ...]:
    """Return the week issue of a band in working days on an unstated week.

    Returns:
        :func:`_week_assumed` when it applies, else nothing.
    """
    return (_week_assumed(),) if band.working_days and terms.week_days is None else ()


def _week_assumed() -> CalculationIssue:
    """Return the notice that a six-day week was assumed for working days.

    Returns:
        A provisional issue whose message names
        ``Employment.full_time_week_days``: the amount stands, and a five-day
        week would pay the working days over 22, not 26.
    """
    return assumed_week_issue(
        NOTICE,
        "notice_week_days_assumed",
        "the notice is in working days",
        "; a five-day week pays the working days over 22, not 26",
    )
