"""Classify individual pay and apply it to a level's fixed allowances."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

_ZERO = Decimal(0)
_CENT = Decimal("0.01")
_MONTHS = 12


def outside_tfr(ccnl: CCNL) -> bool:
    """Return whether the TFR base of ``ccnl`` has no individual element.

    Returns:
        ``True`` when its rule says so (``SupplementTfrRule.individual``).
    """
    work = ccnl.work_rules
    rule = None if work is None else work.supplement_tfr
    return rule is not None and rule.individual is SupplementTfr.EXCLUDED


def with_allowances(
    level: Level,
    elements: tuple[IndividualElement, ...],
    amounts: dict[str, Decimal],
    day: date,
    whole_at_part_time: dict[str, RuleProvenance],
) -> Level:
    """Apply individual pay and its classification to one level.

    Returns:
        The level with its adjusted and individual allowances.
    """
    allowances = tuple(
        line
        for a in level.fixed_allowances
        for line in (
            _absorbed(a, elements, amounts, day)
            if a.absorbed_by_individual_excess
            else (a,)
        )
    )
    added = tuple(
        _individual_line(
            e.code,
            amounts[e.code],
            e.extra_months,
            e.tfr_relevant,
            whole_at_part_time.get(e.code),
        )
        for e in elements
    )
    return level.model_copy(update={"fixed_allowances": (*allowances, *added)})


def _individual_line(
    code: str,
    monthly: Decimal,
    extra_months: bool,
    tfr_relevant: bool,
    whole_at_part_time: RuleProvenance | None = None,
) -> Allowance:
    """Build the allowance, retaining the source of any proration exception.

    Returns:
        The individual allowance at the stated monthly amount.
    """
    return Allowance(
        code=code,
        description=f"individual element {code}",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=monthly),
            )
        ),
        months_per_year=None if extra_months else _MONTHS,
        tfr_relevant=tfr_relevant,
        apprenticeship_pct_relevant=False,
        individual=True,
        part_time_proportionable=whole_at_part_time is None,
        provenance=whole_at_part_time,
    )


def _absorbed(
    allowance: Allowance,
    elements: tuple[IndividualElement, ...],
    amounts: dict[str, Decimal],
    day: date,
) -> tuple[Allowance, ...]:
    """Return ``allowance`` net of the individual pay that absorbs it.

    An element paid only twelve times absorbs the allowance in the months
    it is paid, not in an extra month it is not paid in (Turismo art. 145,
    maintainer decision of 2026-12-07, worker-favourable reading).  The
    allowance is reduced by every absorbing element, as the hourly base
    reads it; the part the twelve-month elements absorb comes back as an
    individual line paid in every month, which those elements give up in
    ``amounts``: an ordinary month pays the same total, an extra month the
    allowance net of the elements paid in it.

    Returns:
        The reduced allowance, and the line of the part the twelve-month
        elements absorb when there is one.
    """
    chosen = _absorbing(allowance, elements)
    every = sum((amounts[e.code] for e in chosen), _ZERO)
    reduced = _offset_allowance(allowance, every, day)
    period = allowance.monthly.period_at(day)
    paid_in_extra = allowance.months_per_year is None or (
        allowance.months_per_year > _MONTHS
    )
    if period is None or period.value is None or not paid_in_extra:
        return (reduced,)
    extra = sum((amounts[e.code] for e in chosen if e.extra_months), _ZERO)
    gap = max(_ZERO, period.value - extra) - max(_ZERO, period.value - every)
    if not gap:
        return (reduced,)
    left = gap
    for element in (e for e in chosen if not e.extra_months):
        cut = min(left, amounts[element.code])
        amounts[element.code] -= cut
        left -= cut
    code = f"{allowance.code}_EXTRA_MONTHS"
    return (reduced, _individual_line(code, gap, True, allowance.tfr_relevant))


def _absorbing(
    allowance: Allowance, elements: tuple[IndividualElement, ...]
) -> tuple[IndividualElement, ...]:
    """Return the individual elements that absorb ``allowance``.

    Returns:
        The elements of ``absorbing_codes`` when the allowance names them,
        the absorbable elements when it takes only those, every element
        otherwise.
    """
    if allowance.absorbing_codes:
        codes = allowance.absorbing_codes
        return tuple(e for e in elements if e.code in codes)
    if allowance.absorbed_by_absorbable_only:
        return tuple(e for e in elements if e.absorbable)
    return elements


def _offset_allowance(allowance: Allowance, excess: Decimal, day: date) -> Allowance:
    """Keep individual pay whole and pay only the unabsorbed allowance.

    The absorption stops at ``absorbed_share`` of the allowance, rounded
    down to the cent so it never passes the share.  Only the tranche in
    force on ``day`` is lowered: the other tranches of the series stay, so
    a tranche that ends before a later one (an allowance of zero until 1
    August, then 51.65) keeps the series valid, its last tranche open.

    Returns:
        A copy with the remaining amount for this month, or the original
        allowance outside its validity period or with nothing absorbed.
    """
    period = allowance.monthly.period_at(day)
    if period is None or period.value is None:
        return allowance
    if allowance.absorbed_share is not None:
        cap = period.value * allowance.absorbed_share
        excess = min(excess, cap.quantize(_CENT, rounding=ROUND_DOWN))
    if excess <= _ZERO:
        return allowance
    lowered = period.model_copy(update={"value": max(_ZERO, period.value - excess)})
    monthly = TimeSeries(
        periods=tuple(
            lowered if p.valid_from == period.valid_from else p
            for p in allowance.monthly.periods
        )
    )
    return allowance.model_copy(update={"monthly": monthly})
