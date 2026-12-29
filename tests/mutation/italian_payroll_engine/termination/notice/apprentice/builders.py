"""Terms of an apprentice whose training ends, for the notice of the level."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.termination.notice.services import NoticeTerms

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.seniority.inputs import SeniorityFact
    from italian_payroll_engine.termination.notice.models import NoticeRules

__all__ = ["terms_of"]


def terms_of(
    rules: NoticeRules,
    seniority: SeniorityFact | None,
    training_end: date,
    *,
    week: int | None = 5,
    level: str = "2",
) -> NoticeTerms:
    """Return the terms of an apprentice of ``level``.

    Returns:
        The terms; the training ends on ``training_end``.
    """
    return NoticeTerms(
        rules=rules,
        level=level,
        seniority=seniority,
        ended_on=training_end,
        ended_by=None,
        just_cause=False,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(13),
        rule="ccnl/x:work_rules.notice",
        rule_version="2026",
        week_days=week,
        training_ended_on=training_end,
    )
