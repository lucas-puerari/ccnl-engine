"""A change of level inside the month of a run: the pay of each stretch.

A worker promoted on a day other than the first of a month is paid the
level before for the days before the promotion and the new level from it
(Commercio and Terziario art. 118, DMO art. 102: "Il lavoratore promosso a
livello superiore ha diritto alla retribuzione contrattuale del nuovo
livello").  No text read says how the month is split: the engine shares it by
the payable days of the CCNL daily quota on each side of the promotion.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, NoReturn

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.hourly.rules import (
    selected_hourly_rate,
)
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = [
    "MonthChange",
    "MonthSegment",
    "blended",
    "blended_segments",
    "month_change",
    "segment_shares",
]

_FEATURE = "employment_change"
_PAYING = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


@dataclass(frozen=True)
class MonthChange:
    """The level before a promotion inside the month and the share after it.

    Attributes:
        from_level: Level code before the promotion.
        share: Payable days from the promotion over the payable days the
            employment covers in the month.
        starts_on: Day of the promotion.
    """

    from_level: str
    share: Decimal
    starts_on: date


@dataclass(frozen=True)
class MonthSegment:
    """Terms of the employment from a day of the month of a run.

    Attributes:
        starts_on: First day of the terms.
        level_code: Level in force from it.
        weekly_hours: Weekly hours in force from it, ``None`` for full time.
        seniority: Seniority on it, ``None`` for that of the run.
    """

    starts_on: date
    level_code: str
    weekly_hours: WeeklyHours | None = None
    seniority: SeniorityFact | None = None


def segment_shares(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[Decimal, ...]:
    """Return the share of the month each segment of the request pays.

    The payable days of the CCNL daily quota from each segment to the day
    before the next (or the end of the employed days) over those of the
    month, as for a promotion inside the month; rejected
    (``InvalidInputError``) like :func:`month_change`.

    Returns:
        One share per segment of ``request.month_segments``, in their order.
    """
    segments = request.month_segments
    what = _changed(segments)
    levels = tuple(s.level_code for s in segments)
    method = _method(ccnl, request, levels, what)
    first, last, rest = _span(request)
    total = payable_days(method, first, last, rest)
    if not total:
        _reject("the employment covers no payable day of the month", what)
    ends = [s.starts_on - timedelta(days=1) for s in segments[1:]] + [last]
    return tuple(
        Decimal(payable_days(method, max(first, s.starts_on), min(end, last), rest))
        / Decimal(total)
        for s, end in zip(segments, ends, strict=True)
    )


def blended_segments(
    parts: tuple[tuple[MonthlyPayChain, Decimal], ...],
) -> MonthlyPayChain:
    """Return the chain of a month paid by stretches, one chain per share.

    Each component sums the one of every stretch times its share, rounded
    to the cent apart; one of the same amount on every stretch keeps it
    whole (:func:`_shared`).  The limitations are those of the last stretch.

    Returns:
        The chain of the month.
    """
    codes: dict[str, Allowance] = {}
    values: dict[str, list[tuple[Decimal, Decimal]]] = {}
    for chain, share in parts:
        for allowance, value in chain.allowances:
            codes[allowance.code] = allowance
            values.setdefault(allowance.code, []).append((value, share))
    whole = len(parts)
    return replace(
        parts[-1][0],
        base=_shared([(c.base, s) for c, s in parts], whole),
        seniority=_shared([(c.seniority, s) for c, s in parts], whole),
        allowances=tuple((codes[k], _shared(values[k], whole)) for k in codes),
        seniority_by_category=any(c.seniority_by_category for c, _ in parts),
    )


def _shared(pieces: list[tuple[Decimal, Decimal]], whole: int) -> Decimal:
    """Return a component paid by stretches: each value times its share.

    A value equal on all ``whole`` stretches is kept whole: split and rounded
    apart it could lose a cent (31.00 at 7/22, 8/22, 7/22 is 30.99).

    Returns:
        The amount, each piece rounded to the cent.
    """
    amounts = {value for value, _ in pieces}
    if len(pieces) == whole and len(amounts) == 1:
        return amounts.pop()
    return sum((money(value * share) for value, share in pieces), Decimal(0))


def month_change(
    request: PeriodCalculationRequest, ccnl: CCNL, run_kind: RunKind
) -> MonthChange | None:
    """Return the promotion inside the month of a run that pays it, if any.

    The month is rejected (``InvalidInputError``) when the CCNL sets no
    daily quota whose payable days are defined, pays a category by the
    hour, or the employment covers no payable day of the month.

    Returns:
        The level before and the share of the days from the promotion;
        ``None`` for an extra-month run or a promotion on the first of a month.
    """
    seniority = request.seniority
    promotion = None if seniority is None else seniority.promotion
    month = request.period_id
    if (
        request.month_segments
        or promotion is None
        or run_kind not in _PAYING
        or (promotion.effective_on.year, promotion.effective_on.month)
        != (month.year, month.month)
        or promotion.effective_on.day == 1
    ):
        return None
    method = _method(ccnl, request, (promotion.from_level, request.level_code))
    first, last, rest = _span(request)
    total = payable_days(method, first, last, rest)
    after = payable_days(method, max(first, promotion.effective_on), last, rest)
    if not total:
        _reject("the employment covers no payable day of the month")
    share = Decimal(after) / Decimal(total)
    return MonthChange(promotion.from_level, share, promotion.effective_on)


def _changed(segments: tuple[MonthSegment, ...]) -> tuple[str, str]:
    """Return what the stretches of a month change, and the field stating it.

    Returns:
        ``("a change of hours", ...)``, of level, or of level and hours, with
        the plan field of the changes.
    """
    parts = [
        name
        for name, values in (
            ("level", {s.level_code for s in segments}),
            ("hours", {s.weekly_hours for s in segments}),
        )
        if len(values) > 1
    ]
    change = f"a change of {' and '.join(parts) or 'terms'}"
    return change, "CompetenceYearPlan.employment_changes"


_PROMOTION = ("a change of level", "SeniorityFact.promotion")


def _method(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    levels: tuple[str, ...],
    what: tuple[str, str] = _PROMOTION,
) -> DailyDivisorMethod:
    rules = None if ccnl.work_rules is None else ccnl.work_rules.absence_rules
    method = None if rules is None else rules.daily_divisor_method
    if _by_the_hour(ccnl, request, levels):
        _reject("a worker paid by the hour has no monthly pay to split", what)
    if method is None:
        _reject("the CCNL sets no daily quota whose payable days split the month", what)
    return method


def _by_the_hour(
    ccnl: CCNL, request: PeriodCalculationRequest, levels: tuple[str, ...]
) -> bool:
    """Return whether the CCNL may pay the worker of ``request`` by the hour.

    A rate selected by the stated roles at a level of the month, or a
    category the CCNL pays by the hour that is the stated one or may be it
    (``None``), pays by the hour; a CCNL whose hourly pay is only for other
    roles or categories (Turismo's extras) still splits the month of a
    worker paid by the month.

    Returns:
        ``True`` when any stretch of the month may be paid by the hour.
    """
    spec = ccnl.parameters.hourly_pay
    if spec is None:
        return False
    selected = any(
        selected_hourly_rate(spec, request.roles, level) is not None for level in levels
    )
    category = request.category
    hourly_category = bool(spec.categories) and (
        category is None or category in spec.categories
    )
    return selected or hourly_category or not set(levels).isdisjoint(spec.levels)


def _span(request: PeriodCalculationRequest) -> tuple[date, date, int]:
    month = request.period_id
    first = date(month.year, month.month, 1)
    last = first + timedelta(days=calendar.monthrange(month.year, month.month)[1] - 1)
    period = request.employment_period
    span = None if period is None else period.span_in_month(month.year, month.month)
    return *(span or (first, last)), request.weekly_rest_day.number


def _reject(reason: str, what: tuple[str, str] = _PROMOTION) -> NoReturn:
    change, field = what
    msg = f"{change} inside the month of the run cannot be paid: {reason}"
    raise InvalidInputError(msg, field=field, feature=_FEATURE)


def blended(
    before: MonthlyPayChain, after: MonthlyPayChain, share: Decimal
) -> MonthlyPayChain:
    """Return the chain of a month paid at ``before`` and then at ``after``.

    Each component is the one of ``before`` times ``1 - share`` plus the one
    of ``after`` times ``share``, rounded to the cent apart; an allowance of
    one level only counts zero on the other, and a component equal on both
    levels keeps its amount (:func:`_shared`).

    Returns:
        The chain of the month.
    """
    rest = Decimal(1) - share
    old = {a.code: (a, v) for a, v in before.allowances}
    new = {a.code: (a, v) for a, v in after.allowances}
    zero = (None, Decimal(0))
    allowances = tuple(
        (
            (new.get(code) or old[code])[0],
            _shared(
                [(old.get(code, zero)[1], rest), (new.get(code, zero)[1], share)], 2
            ),
        )
        for code in {**old, **new}
    )
    return replace(
        after,
        base=_shared([(before.base, rest), (after.base, share)], 2),
        seniority=_shared([(before.seniority, rest), (after.seniority, share)], 2),
        allowances=allowances,
        seniority_by_category=(
            before.seniority_by_category or after.seniority_by_category
        ),
    )
