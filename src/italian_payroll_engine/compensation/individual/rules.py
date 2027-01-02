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
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.individual.allowance.rules import (
    outside_tfr,
    with_allowances,
)
from italian_payroll_engine.compensation.individual.inputs import FEATURE
from italian_payroll_engine.compensation.individual.promotion.rules import (
    absorb_promotion,
)
from italian_payroll_engine.compensation.individual.step.rules import (
    paid_step_increase,
    relative_reduction,
    shared_absorption,
    step_increase,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError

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
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = [
    "individual_element_decisions",
    "monthly_on",
    "with_individual_elements",
]

_ZERO = Decimal(0)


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
    return price_individual_elements(
        ccnl, level_code, elements, day, seniority, request=request, category=category
    )[0]


def price_individual_elements(
    ccnl: CCNL,
    level_code: str,
    elements: tuple[IndividualElement, ...],
    day: date,
    seniority: SeniorityFact | None = None,
    *,
    request: PeriodCalculationRequest | None = None,
    category: WorkerCategory | None = None,
) -> tuple[CCNL, tuple[CalculationDecision, ...] | None]:
    """Settle awards and promotion on the same balances used for pay.

    Returns:
        The adjusted CCNL and, for the award or promotion policies, its decisions
        before any subsequent level transition. Other CCNLs retain their decisions.
    """
    worker = next((lv for lv in ccnl.levels if lv.code == level_code), None)
    if worker is None or (
        not elements
        and not any(a.absorbed_by_individual_excess for a in worker.fixed_allowances)
    ):
        return ccnl, None
    elements = _effective_elements(ccnl, elements, day, request)
    priced = _ordinary_amounts(
        ccnl, worker, elements, day, seniority, request, category
    )
    amounts = {code: amount for code, (amount, _) in priced.items()}

    def ordinary_at(table: CCNL, grade: Level) -> dict[str, Decimal]:
        """Measure ordinary pay without the contested part of a table rise.

        Returns:
            Monthly amounts for this comparison only.
        """
        return {
            code: amount
            for code, (amount, _) in _ordinary_amounts(
                table, grade, elements, day, seniority, request, category
            ).items()
        }

    settled = absorb_promotion(
        ccnl, worker, elements, amounts, day, seniority, ordinary_pricing=ordinary_at
    )
    decisions = _settlement_decisions(ccnl, elements, priced, settled, day)
    whole = ccnl.parameters.individual_elements_whole_at_part_time
    levels = tuple(
        with_allowances(level, elements, dict(settled), day, whole)
        for level in ccnl.levels
    )
    return ccnl.model_copy(update={"levels": levels}), decisions


def _effective_elements(
    ccnl: CCNL,
    elements: tuple[IndividualElement, ...],
    day: date,
    request: PeriodCalculationRequest | None,
) -> tuple[IndividualElement, ...]:
    """Apply award rules before pricing and classify the resulting elements.

    Returns:
        The elements in force, with their TFR flags for this agreement.
    """
    awards = ccnl.parameters.individual_awards
    if awards:
        roles = frozenset() if request is None else request.held_roles
        elements = tuple(
            awards[e.code].apply(e, roles, day) if e.code in awards else e
            for e in elements
        )
    classified = {
        code for group in ccnl.meta.public_end_of_service_items for code in group.codes
    }
    outside = outside_tfr(ccnl)
    return tuple(
        replace(
            e, tfr_relevant=e.code in classified or (e.tfr_relevant and not outside)
        )
        for e in elements
    )


def _ordinary_amounts(
    ccnl: CCNL,
    worker: Level,
    elements: tuple[IndividualElement, ...],
    day: date,
    seniority: SeniorityFact | None,
    request: PeriodCalculationRequest | None,
    category: WorkerCategory | None,
) -> dict[str, tuple[Decimal, RelativeAbsorption | None]]:
    """Price ordinary absorption against the worker's single grade.

    Returns:
        Each ordinary amount with its applicable relative clause, if any.
    """
    shared = shared_absorption(
        ccnl, worker.code, elements, day, seniority, request, category
    )
    return {
        e.code: _amount_on(
            ccnl,
            e,
            worker,
            day,
            seniority,
            request=request,
            category=category,
            shared=shared.get(e.code),
        )
        for e in elements
    }


def _settlement_decisions(
    ccnl: CCNL,
    elements: tuple[IndividualElement, ...],
    ordinary: dict[str, tuple[Decimal, RelativeAbsorption | None]],
    settled: dict[str, Decimal],
    day: date,
) -> tuple[CalculationDecision, ...] | None:
    """Explain the balances used for pay when a settlement policy is configured.

    Returns:
        Decisions for the effective elements, or None for the ordinary decision path.
    """
    awards = ccnl.parameters.individual_awards
    policy = ccnl.parameters.promotion_absorption
    if not awards and policy is None:
        return None
    return tuple(
        _decision(ccnl, day, e, settled[e.code], _source(ccnl, e, ordinary[e.code][1]))
        for e in elements
    )


def _source(
    ccnl: CCNL, element: IndividualElement, relative: RelativeAbsorption | None
) -> SourceLocation | None:
    """Find the citation for a settled balance.

    Returns:
        Its promotion, relative absorption or award citation, in that order.
    """
    policy = ccnl.parameters.promotion_absorption
    if policy is not None and element.code in policy.codes:
        return policy.provenance.location
    if relative is not None:
        return relative.provenance.location
    award = ccnl.parameters.individual_awards.get(element.code)
    return None if award is None else award.provenance.location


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


def individual_element_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return one decision per individual element of the run.

    Returns:
        ``individual_element_absorbed`` for an absorbable element the
        increases of the minimo reduced, with the stated amount and the
        amount on the run, else ``individual_element_paid``; the amounts
        are full-time monthly.
    """
    contract = ctx.contract
    if contract.individual_decisions is not None:
        return contract.individual_decisions
    elements = ctx.request.individual_elements
    if not elements:
        return ()
    day = contract.tctx.pay
    ccnl = contract.ccnl
    priced = _ordinary_amounts(
        ccnl,
        contract.level,
        elements,
        day,
        ctx.request.seniority,
        ctx.request,
        ctx.worker_category,
    )
    return tuple(
        _decision(
            ccnl,
            day,
            e,
            paid,
            None if relative is None else relative.provenance.location,
        )
        for e in elements
        for paid, relative in (priced[e.code],)
    )


def _decision(
    ccnl: CCNL,
    day: date,
    element: IndividualElement,
    paid: Decimal,
    source: SourceLocation | None,
) -> CalculationDecision:
    """Explain a full-time monthly amount and its citation.

    Returns:
        The final paid or absorbed decision.
    """
    ruleset = ccnl.ruleset
    inputs: dict[str, Decimal | str] = {
        "element": element.code,
        "stated": element.monthly,
    }
    if element.as_of is not None:
        inputs["as_of"] = element.as_of.isoformat()
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="individual_element_absorbed"
        if paid < element.monthly
        else "individual_element_paid",
        rule=f"ccnl/{ccnl.meta.ccnl_id}" if ruleset is None else ruleset.id,
        rule_version=str(day.year) if ruleset is None else ruleset.version,
        inputs=inputs,
        source=source,
        amount=paid,
    )
