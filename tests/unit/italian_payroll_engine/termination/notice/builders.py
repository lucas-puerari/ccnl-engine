"""Notice terms and handler contexts built by hand for the notice tests.

The default worker is a Poste Italiane level D with 14 payments of 2,000
EUR a month: the monthly pay with the ratei of art. 2121 c.c. is
2,000 x 14 / 12 = 2,333.333.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.models import NoticeRules

__all__ = ["handler_context", "hourly_rules", "notice_of", "notice_terms_of"]


def notice_of(ccnl_id: str) -> NoticeRules:
    """Return the notice of a bundled CCNL.

    Returns:
        Its ``work_rules.notice``.
    """
    return present(present(load_ccnl(ccnl_id).work_rules).notice)


def hourly_rules(cause: TerminationCause) -> NoticeRules:
    """Return two calendar weeks of notice counted in scheduled hours.

    Returns:
        The Poste rules with one band of level D for ``cause``, from the day
        after the act.
    """
    band = NoticeBand(levels=("D",), causes=(cause,), days=14, scheduled_hours=True)
    return notice_of("poste-italiane-k700").model_copy(
        update={"bands": (band,), "starts": "day_after"}
    )


def notice_terms_of(**changes: object) -> NoticeTerms:
    """Return the terms of a resignation of 2026, with ``changes``.

    Returns:
        The terms: Poste level D hired on 1 January 2025, ending on 31 March
        2026 by a resignation without just cause.
    """
    base: dict[str, object] = {
        "rules": notice_of("poste-italiane-k700"),
        "level": "D",
        "seniority": SeniorityFact.since(
            date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        "hired_on": date(2025, 1, 1),
        "ended_on": date(2026, 3, 31),
        "ended_by": TerminationCause.RESIGNATION,
        "just_cause": False,
        "permanent": True,
        "monthly": Decimal(2000),
        "yearly_payments": Decimal(14),
        "rule": "test-rule",
        "rule_version": "2026",
    }
    base.update(changes)
    return NoticeTerms(**base)  # type: ignore[arg-type]


def handler_context(
    terms: NoticeTerms | None, paid_on: date = date(2026, 3, 27)
) -> _EventHandlerCtx:
    """Return the context of a notice event of the run paid on ``paid_on``.

    Returns:
        The handler context, the event ``notice-1``.
    """
    threshold = FringeThreshold(
        amount=Decimal(1000),
        with_children=False,
        higher=Decimal(2000),
        tax_year=paid_on.year,
        missing_fact=None,
        rule="fringe",
        rule_version=str(paid_on.year),
        source=None,
    )
    ctx = event_context(
        CompetencePeriod(year=paid_on.year, month=paid_on.month),
        paid_on,
        bundled_policies(),
        PolicyContext(year=paid_on.year, as_of=paid_on),
        threshold,
    )
    return replace(ctx, evt_id="notice-1", notice=terms)
