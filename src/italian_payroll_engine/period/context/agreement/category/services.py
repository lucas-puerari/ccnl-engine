"""The CCNL of the run in each category, when the category is not known.

The premiums of a level that holds operai and impiegati can go by the
category.  A run that does not state it loads the CCNL as that of each, so
that every rule on the premiums (sub-sector, options, roles, cohorts) applies
to both alike (:mod:`~italian_payroll_engine.working_time.category.services` prices
them).
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.services import resolve_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.period.context.agreement.services import load_contract

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.working_time.models import TimeSupplements

__all__ = ["with_premiums"]

_PREMIUM_EVENTS = (OvertimeEvent, NightShiftEvent, HolidayWorkEvent, ShiftWorkEvent)
#: The two columns a CCNL prints; the quadri take that of the impiegati.
_CATEGORIES = (WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO)


def _premiums_by_category(ccnl: CCNL) -> bool:
    """Return whether a premium of the CCNL is for some categories.

    Returns:
        ``True`` when a time band, of the CCNL or of a sub-sector, names one.
    """
    work = ccnl.work_rules
    if work is None:
        return False
    tables: tuple[TimeSupplements | None, ...] = (
        work.time_supplements,
        *(rules.time_supplements for rules in work.subsector_rules.values()),
    )
    return any(
        any(b.categories for b in table.overtime_bands)
        or any(b.categories for b in table.supplement_bands)
        for table in tables
        if table is not None
    )


def with_premiums(
    contract: RunContract, request: PeriodCalculationRequest, repo: KnowledgeRepository
) -> RunContract:
    """Return ``contract`` with the CCNL of each category the worker may have.

    Returns:
        ``contract`` unchanged when the request or the level gives the
        category, the run has no work a premium is due on, or no premium of
        the CCNL goes by category.
    """
    if (
        request.category is not None
        or contract.level.category is not None
        or not any(isinstance(e, _PREMIUM_EVENTS) for e in request.events)
        or not _premiums_by_category(resolve_ccnl(repo, request.ccnl_id))
    ):
        return contract
    return replace(
        contract,
        by_category=tuple(
            (category, load_contract(replace(request, category=category), repo).ccnl)
            for category in _CATEGORIES
        ),
    )
