"""Individual pay elements as fixed allowances of the level of a run.

Each :class:`~italian_payroll_engine.compensation.individual.inputs.IndividualElement`
of the employment joins the fixed allowances of every level, so the pay chain
treats it like a CCNL allowance: part time, a partial month and the ratei
of an extra month scale it, and its flags decide the extra months and the
TFR base, unless the CCNL keeps every such element out of the base.  An
apprentice is paid the agreed amount whole: the apprenticeship percentage
reduces the CCNL elements only.

An absorbable element (superminimo assorbibile) is reduced by the
increases of the minimo tabellare of the level from the day its amount is
stated to the competence date of the run, never below zero: the increases
of a renewal replace the individual amount instead of adding to it.  A
cut of the minimo does not raise it.  A CCNL can forbid it for the increases
from a day on (``CCNLParameters.minimum_not_absorbed_from``).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.individual.inputs import FEATURE
from italian_payroll_engine.compensation.individual.step.rules import (
    paid_step_increase,
    relative_reduction,
    shared_absorption,
    step_increase,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.compensation.individual.step.models import (
        RelativeAbsorption,
    )
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = [
    "individual_element_decisions",
    "monthly_on",
    "with_individual_elements",
]

_ZERO = Decimal(0)
_CENT = Decimal("0.01")
_MONTHS = 12


def monthly_on(
    element: IndividualElement,
    level: Level,
    day: date,
    not_absorbed_from: date | None = None,
    steps: Decimal = _ZERO,
) -> Decimal:
    """Return the full-time monthly amount of ``element`` on ``day``.

    The increases of the minimo from ``not_absorbed_from`` on add to the
    element and do not reduce it.

    Returns:
        The stated amount, less the increases subject to absorption, never
        below zero. A steps-only element deducts ``steps`` without reading
        the minima; ordinary absorption also reads the increase of the
        minimo of ``level`` since :attr:`~IndividualElement.as_of`.

    Raises:
        InvalidInputError: When the level has no minimo on the ``as_of``
            day of an absorbable element.
    """
    if element.steps_only:
        return max(_ZERO, element.monthly - steps)
    if not element.absorbable or element.as_of is None:
        return element.monthly
    then = level.base_salary.period_at(element.as_of)
    if then is None or then.value is None:
        msg = (
            f"IndividualElement {element.code!r} is stated on {element.as_of}, "
            f"a day the level {level.code} has no minimo to absorb from"
        )
        raise InvalidInputError(msg, field="IndividualElement.as_of", feature=FEATURE)
    if not_absorbed_from is not None:
        day = max(element.as_of, min(day, not_absorbed_from - timedelta(days=1)))
    increase = max(_ZERO, level.base_salary.value_at(day) - then.value)
    return max(_ZERO, element.monthly - increase - steps)


def with_individual_elements(
    ccnl: CCNL,
    level_code: str,
    elements: tuple[IndividualElement, ...],
    day: date,
    seniority: SeniorityFact | None = None,
    *,
    request: PeriodCalculationRequest | None = None,
    category: WorkerCategory | None = None,
) -> CCNL:
    """Return the CCNL with the elements among the allowances of every level.

    The elements are the worker's own: each is valued on the level of the
    worker ``level_code`` (an absorbable one by the increases of its
    minimo, as :func:`individual_element_decisions` reports it) and joins
    every level at that amount, so the chain of an apprentice paid on
    another level (under-classification, the midpoint of two levels, a
    reference level) pays it whole as the chain of the destination would.

    Returns:
        ``ccnl`` unchanged without elements or without the level (the run
        reports the unknown level); else a copy whose levels pay each
        element, at its amount on ``day``, as a fixed allowance.
    """
    worker = next((lv for lv in ccnl.levels if lv.code == level_code), None)
    if worker is None or (
        not elements
        and not any(a.absorbed_by_individual_excess for a in worker.fixed_allowances)
    ):
        return ccnl
    classified = {
        code for group in ccnl.meta.public_end_of_service_items for code in group.codes
    }
    outside = _outside_tfr(ccnl)
    elements = tuple(
        replace(
            e, tfr_relevant=e.code in classified or (e.tfr_relevant and not outside)
        )
        for e in elements
    )
    shared = shared_absorption(
        ccnl, worker.code, elements, day, seniority, request, category
    )
    amounts = {
        e.code: _amount_on(
            ccnl,
            e,
            worker,
            day,
            seniority,
            request=request,
            category=category,
            shared=shared.get(e.code),
        )[0]
        for e in elements
    }
    whole = ccnl.parameters.individual_elements_whole_at_part_time
    levels = tuple(
        _with(level, elements, dict(amounts), day, whole) for level in ccnl.levels
    )
    return ccnl.model_copy(update={"levels": levels})


def _amount_on(
    ccnl: CCNL,
    element: IndividualElement,
    level: Level,
    day: date,
    seniority: SeniorityFact | None,
    *,
    request: PeriodCalculationRequest | None = None,
    category: WorkerCategory | None = None,
    shared: Decimal | None = None,
) -> tuple[Decimal, RelativeAbsorption | None]:
    """Value individual pay under the relative or ordinary absorption rule.

    Returns:
        The monthly pay and the applicable relative clause, if any.
    """
    relative = _relative_clause(ccnl, level, element)
    if element.as_of is None:
        return element.monthly, None
    if shared is not None:
        return element.monthly - shared, relative
    if element.steps_only:
        steps = paid_step_increase(
            ccnl,
            level.code,
            seniority,
            element.as_of,
            day,
            request=request,
            category=category,
        )
        return monthly_on(element, level, day, steps=steps), None
    if not element.absorbable:
        return element.monthly, None
    if relative is not None:
        absorbed = relative_reduction(
            ccnl,
            relative,
            seniority,
            element.as_of,
            day,
            request=request,
            category=category,
        )
        return max(_ZERO, element.monthly - absorbed), relative
    return monthly_on(
        element,
        level,
        day,
        ccnl.parameters.minimum_not_absorbed_from,
        step_increase(ccnl, level.code, seniority, element.as_of, day),
    ), None


def _relative_clause(
    ccnl: CCNL, level: Level, element: IndividualElement
) -> RelativeAbsorption | None:
    """Find the guarantee clause of the element.

    Returns:
        The clause for an absorbable guarantee in its designated grade, else None.
    """
    relative = ccnl.parameters.relative_individual_absorption
    if (
        relative is not None
        and element.absorbable
        and not element.steps_only
        and (level.code, element.code) == (relative.level, relative.code)
    ):
        return relative
    return None


def _outside_tfr(ccnl: CCNL) -> bool:
    """Return whether the TFR base of ``ccnl`` has no individual element.

    Returns:
        ``True`` when its rule says so (``SupplementTfrRule.individual``).
    """
    work = ccnl.work_rules
    rule = None if work is None else work.supplement_tfr
    return rule is not None and rule.individual is SupplementTfr.EXCLUDED


def _with(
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


def individual_element_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return one decision per individual element of the run.

    Returns:
        ``individual_element_absorbed`` for an absorbable element the
        increases of the minimo reduced, with the stated amount and the
        amount on the run, else ``individual_element_paid``; the amounts
        are full-time monthly.
    """
    elements = ctx.request.individual_elements
    if not elements:
        return ()
    contract = ctx.contract
    day = contract.tctx.pay
    ccnl = contract.ccnl
    ruleset = ccnl.ruleset
    shared = shared_absorption(
        ccnl,
        contract.level.code,
        elements,
        day,
        ctx.request.seniority,
        ctx.request,
        ctx.worker_category,
    )
    decisions = []
    for element in elements:
        paid, relative = _amount_on(
            ccnl,
            element,
            contract.level,
            day,
            ctx.request.seniority,
            request=ctx.request,
            category=ctx.worker_category,
            shared=shared.get(element.code),
        )
        absorbed = paid < element.monthly
        inputs: dict[str, Decimal | str] = {
            "element": element.code,
            "stated": element.monthly,
        }
        if element.as_of is not None:
            inputs["as_of"] = element.as_of.isoformat()
        decisions.append(
            CalculationDecision(
                capability=FEATURE,
                status=CalculationStatus.FINAL,
                reason_code="individual_element_absorbed"
                if absorbed
                else "individual_element_paid",
                rule=f"ccnl/{ccnl.meta.ccnl_id}" if ruleset is None else ruleset.id,
                rule_version=str(day.year) if ruleset is None else ruleset.version,
                inputs=inputs,
                source=None if relative is None else relative.provenance.location,
                amount=paid,
            )
        )
    return tuple(decisions)
