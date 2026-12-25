"""The level of the day of a fixed term a CCNL places below its own.

The clause lowers the classification, not the minimum alone, so the whole run
reads the lower level: the increments, the hour, the sick pay, the extra
months and the TFR.  A part that starts inside a month splits it as a change
of level does (:class:`~ccnl_engine.compensation.change.rules.MonthSegment`);
it is no promotion, so no increment is priced again.

The parts are whole months, the earlier ones shorter in an odd term: fifteen
months are seven and eight.  They are those of the length first agreed
(``FixedTerm.planned_months``), so an extension never takes a worker back to
the level of an earlier part; past it the level of the last part holds.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.catalog.services import resolve_ccnl
from ccnl_engine.compensation.change.rules import MonthSegment
from ccnl_engine.compensation.entry.service import months_later
from ccnl_engine.compensation.ladder.rules import level_below, levels_for
from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.errors import (
    InvalidInputError,
    MissingRequiredFactError,
    UnknownLevelError,
)
from ccnl_engine.run.models import RunKind, run_identifier

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.entry.term.models import FixedTermEntryPay
    from ccnl_engine.period.requests import PeriodCalculationRequest
    from ccnl_engine.repository import KnowledgeRepository

__all__ = ["on_term_level", "part_starts"]

_FEATURE = "base_salary"
_ENTRY = "FixedTerm.entry_pay"
_PAYING = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def part_starts(
    rule: FixedTermEntryPay, hired_on: date, months: int
) -> tuple[date, ...]:
    """Return the first day of each part of a term of ``months`` months.

    Returns:
        The hire, then the day each further part starts.
    """
    parts = len(rule.levels_below)
    return tuple(
        months_later(hired_on, months * part // parts) for part in range(parts)
    )


def _clause(ccnl: CCNL) -> FixedTermEntryPay:
    """Return the clause a contract with an entry pay asks of the CCNL.

    Returns:
        ``CCNL.fixed_term_entry_pay``.

    Raises:
        InvalidInputError: When the CCNL has none.
    """
    if ccnl.fixed_term_entry_pay is None:
        msg = f"{ccnl.meta.ccnl_id} sets no entry pay of a fixed term"
        raise InvalidInputError(msg, field=_ENTRY, feature=_FEATURE)
    return ccnl.fixed_term_entry_pay


def _agreed(
    rule: FixedTermEntryPay, request: PeriodCalculationRequest, contract: FixedTerm
) -> tuple[date, int]:
    """Return the hire and the agreed months, checked against the clause.

    Returns:
        The first day of the contract and ``planned_months``.

    Raises:
        MissingRequiredFactError: When either is not stated.
        InvalidInputError: When the term first agreed, or the one it was
            extended to, is longer than the clause allows.
    """
    period, months = request.employment_period, contract.planned_months
    if period is None or months is None:
        msg = "the level of a fixed term on the entry pay depends on its length"
        raise MissingRequiredFactError(
            msg,
            feature=_FEATURE,
            ruleset=request.ccnl_id,
            remediation=(
                "State Employment.employment_period and FixedTerm.planned_months."
            ),
        )
    limit, end = months_later(period.started_on, rule.max_months), contract.term_ends_on
    if months > rule.max_months or (end is not None and end >= limit):
        msg = (
            f"the entry pay of a fixed term is for {rule.max_months} months at "
            f"most in {request.ccnl_id}, extensions included"
        )
        raise InvalidInputError(msg, field=_ENTRY, feature=_FEATURE)
    return period.started_on, months


def on_term_level(
    request: PeriodCalculationRequest, repo: KnowledgeRepository
) -> PeriodCalculationRequest:
    """Return ``request`` at the level the fixed term is placed at.

    Returns:
        ``request`` itself without ``FixedTerm.entry_pay``; else a copy at
        the level of the last day of the month, with a stretch from the day
        a part starts inside a month the run pays.
    """
    contract = request.contract_type
    if not isinstance(contract, FixedTerm) or not contract.entry_pay:
        return request
    ccnl = resolve_ccnl(repo, request.ccnl_id)
    rule = _clause(ccnl)
    starts = part_starts(rule, *_agreed(rule, request, contract))
    ladder = levels_for(ccnl.levels, request.employer.subsector)
    codes = {level.code: level for level in ladder}
    year, month = request.period_id.year, request.period_id.month
    paid = run_identifier(request.run, year, month).kind in _PAYING
    first, last = date(year, month, 1), date(year, month, monthrange(year, month)[1])

    def placed(code: str, day: date) -> str:
        if code not in codes:
            raise UnknownLevelError(code, ccnl.meta.ccnl_id)
        part = max(sum(start <= day for start in starts), 1) - 1
        below = rule.levels_below[part]
        return level_below(ladder, codes[code], below, clamp=True).code

    stated = request.month_segments or (
        MonthSegment(first, request.level_code, request.weekly_hours),
    )
    held = {segment.starts_on: segment for segment in stated}
    for day in starts[1:]:
        if paid and first < day <= last and day not in held:
            before = max(start for start in held if start < day)
            held[day] = replace(held[before], starts_on=day)
    segments = tuple(
        replace(held[day], level_code=placed(held[day].level_code, day))
        for day in sorted(held)
    )
    terms = {(s.level_code, s.weekly_hours) for s in segments}
    return replace(
        request,
        level_code=placed(request.level_code, last),
        month_segments=segments if len(terms) > 1 else (),
    )
