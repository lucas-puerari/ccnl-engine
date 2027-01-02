"""Monthly pay components of a derived hourly base."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    IndividualInBase,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
    from italian_payroll_engine.working_time.models import TimeSupplements
    from italian_payroll_engine.working_time.supplement.models import (
        IndividualElementsRule,
    )

#: Code of the seniority increments in ``TimeSupplements.hourly_base_excluded``.
SENIORITY = "seniority"
#: Methods whose only allowance is the contingenza.
_WITH_CONTINGENZA = frozenset({
    HourlyBaseMethod.MINIMO_E_CONTINGENZA,
    HourlyBaseMethod.MINIMO_ANZIANITA_E_CONTINGENZA,
})
#: Bases of a band whose clause names the paga base alone, with the contingenza at
#: most (Turismo art. 126, Terme art. 24 X: the ordinary hours of a Sunday).
_PAGA_BASE_ALONE = frozenset({
    HourlyBaseMethod.MINIMO_TABELLARE,
    HourlyBaseMethod.MINIMO_E_CONTINGENZA,
})


def counts_individual(
    where: IndividualInBase, method: HourlyBaseMethod | None, supplement: bool
) -> bool:
    """Return whether a base holds the individual elements of the worker.

    Returns:
        ``False`` for a band on the paga base alone, whatever the CCNL rule.
    """
    if method in _PAGA_BASE_ALONE:
        return False
    return where is IndividualInBase.INCLUDED or (
        where is IndividualInBase.HOUR_ONLY and not supplement
    )


def base_record(
    supplements: TimeSupplements | None, level: Level | None
) -> RuleProvenance | None:
    """Return the record of the hourly base of ``level``.

    Returns:
        The level's own record, else the CCNL's, ``None`` without either.
    """
    if level is not None and level.hourly_base_provenance is not None:
        return level.hourly_base_provenance
    return None if supplements is None else supplements.hourly_base_provenance


def derives_hourly_base(ccnl: CCNL) -> bool:
    """Return whether the engine derives the hourly base of every level of ``ccnl``.

    A percentage supplement computes nothing without it: the event then
    needs the amount from the caller.

    Returns:
        Whether each level has a verified record of its hourly base and the
        CCNL or the level an hourly divisor.
    """
    work = ccnl.work_rules
    supplements = None if work is None else work.time_supplements
    divisor = bool(ccnl.parameters.hourly_divisor.periods)
    for level in ccnl.levels:
        record = base_record(supplements, level)
        if record is None or record.status is not ProvenanceStatus.VERIFIED:
            return False
        if not divisor and level.hourly_divisor is None:
            return False
    return True


def level_method(level: Level | None, default: HourlyBaseMethod) -> HourlyBaseMethod:
    """Select sourced level pay elements, or the contract's existing method.

    Returns:
        The verified level method, or the contract's method.
    """
    if (
        level is not None
        and level.hourly_base_method is not None
        and level.hourly_base_provenance is not None
    ):
        return level.hourly_base_method
    return default


def week_mismatch(
    level: Level | None, expected: Decimal | None, stated: Decimal | None
) -> bool:
    """Whether the contract divisor belongs to a different full-time week.

    Returns:
        Whether the stated week mismatches the contract week and no level
        divisor overrides it.
    """
    return (
        (level is None or level.hourly_divisor is None)
        and expected is not None
        and stated is not None
        and stated != expected
    )


def components(
    chain: MonthlyPayChain,
    method: HourlyBaseMethod,
    excluded: tuple[str, ...],
    *,
    allowances: tuple[str, ...] | None = None,
) -> tuple[tuple[str, Decimal], ...]:
    """Return the monthly pay elements ``method`` names, from ``chain``.

    Returns:
        The base salary, then the seniority unless ``excluded`` names it
        (Edilizia artigianato art. 57: the items of art. 48 but the scatti),
        then each cash allowance not ``excluded``, as far as the method
        reaches. An explicit list of ``allowances`` narrows the gross method.
    """
    found: list[tuple[str, Decimal]] = [("base_salary", chain.base)]
    if method is HourlyBaseMethod.MINIMO_TABELLARE:
        return tuple(found)
    if method is HourlyBaseMethod.MINIMO_E_SECONDO_LIVELLO:
        found.extend(
            (a.code, v) for a, v in chain.allowances if a.territorial or a.company
        )
        return tuple(found)
    if (
        method is not HourlyBaseMethod.MINIMO_E_CONTINGENZA
        and SENIORITY not in excluded
    ):
        found.append((SENIORITY, chain.seniority))
    if method in _WITH_CONTINGENZA:
        found.extend(
            (a.code, v)
            for a, v in chain.allowances
            if a.code == "CONTINGENZA" and not a.in_kind and not a.individual
        )
    if method is HourlyBaseMethod.GROSS_INCL_ALLOWANCES:
        found.extend(
            (a.code, v)
            for a, v in chain.allowances
            if (not a.in_kind or a.in_global_pay)
            and not a.individual
            and a.code not in excluded
            and (allowances is None or a.code in allowances)
        )
    return tuple(found)


def with_hourly_rates(
    parts: tuple[tuple[str, Decimal], ...],
    chain: MonthlyPayChain,
    codes: tuple[str, ...],
    day: date,
    divisor: Decimal,
) -> tuple[tuple[str, Decimal], ...]:
    """Return ``parts`` with the hourly rate of the allowances of ``codes``.

    An allowance paid by the hour has no monthly amount: it counts its rate on
    ``day`` over the hours of ``divisor``, so the base gains the rate itself.

    Returns:
        The elements, unchanged for a code that is not among them.
    """
    rates = {
        a.code: a.hourly.value_at(day) * divisor
        for a, _ in chain.allowances
        if a.code in codes and a.hourly is not None
    }
    return tuple((code, v + rates.get(code, Decimal(0))) for code, v in parts)


def holds_hour_only(supplements: TimeSupplements | None, base: HourlyBase) -> bool:
    """Tell whether the maggiorazione leaves elements of ``base`` out.

    Returns:
        ``True`` with individual elements the clause pays in the hour only, or
        with an element of ``hourly_base_elements.hour_only``.
    """
    if supplements is None:
        return False
    rule = supplements.individual_elements
    if (
        base.individual == "included"
        and rule is not None
        and rule.in_hourly_base is IndividualInBase.HOUR_ONLY
    ):
        return True
    named = supplements.hourly_base_elements.hour_only
    return any(code in named for code, _ in base.components)


def individual(chain: MonthlyPayChain) -> tuple[tuple[str, Decimal], ...]:
    """Return the individual elements of the worker in ``chain``.

    Returns:
        Each element and its full-time monthly amount.
    """
    return tuple((a.code, v) for a, v in chain.allowances if a.individual)


def named_individual(
    personal: tuple[tuple[str, Decimal], ...], codes: tuple[str, ...]
) -> tuple[tuple[tuple[str, Decimal], ...], str]:
    """Select only the individual pay elements expressly named by a band.

    Returns:
        The matching elements and their inclusion status for the decision.
    """
    selected = tuple(pair for pair in personal if pair[0] in codes)
    return selected, "included" if selected else "not_included"


def ruled_individual(
    personal: tuple[tuple[str, Decimal], ...],
    rule: IndividualElementsRule,
    method: HourlyBaseMethod | None,
    *,
    supplement: bool,
) -> tuple[tuple[tuple[str, Decimal], ...], str]:
    """Select the individual elements the rule of the CCNL puts in a base.

    Args:
        personal: The individual elements of the worker.
        rule: The rule of the CCNL.
        method: Elements of a base of its own, which the codes of the rule do
            not narrow; ``None`` for the hourly base of the CCNL.
        supplement: Whether the base is that of a maggiorazione.

    Returns:
        The elements in the base and their inclusion status for the decision.
    """
    if not counts_individual(rule.in_hourly_base, method, supplement):
        return (), "not_included"
    if method is None and rule.codes is not None:
        return named_individual(personal, rule.codes)
    return personal, "included"


def superminimi(chain: MonthlyPayChain) -> Decimal:
    """Return the individual elements of ``chain`` paid in the extra months.

    Returns:
        Their full-time monthly sum; an element of the twelve months alone,
        as the indemnity for the own vehicle, is not one.
    """
    kept = (v for a, v in chain.allowances if a.individual and not a.months_per_year)
    return sum(kept, Decimal(0))


def in_kind(chain: MonthlyPayChain | None) -> dict[str, Decimal]:
    """Return the benefits in kind of the global pay of ``chain``.

    They are elements of the hour worked (lavoro domestico chiarimento a
    verbale 5), not cash an hour of absence is deducted from.

    Returns:
        The monthly value of each by its code, nothing without a chain.
    """
    allowances = () if chain is None else chain.allowances
    return {a.code: v for a, v in allowances if a.in_kind and a.in_global_pay}


def cash_pay(chain: MonthlyPayChain) -> Decimal:
    """Return the monthly retribuzione di fatto of ``chain``.

    Returns:
        The minimo, the seniority and the cash allowances of the CCNL.
    """
    parts = components(chain, HourlyBaseMethod.GROSS_INCL_ALLOWANCES, ())
    return sum((v for _, v in parts), Decimal(0))


def on_shift(
    base: HourlyBase, supplements: TimeSupplements | None, *, in_shift: bool
) -> HourlyBase:
    """Return ``base`` over the divisor of the workers on shifts.

    Returns:
        The same monthly pay over ``HourlyVariants.shift_divisor``; the base
        unchanged off shifts or without such a divisor.
    """
    variants = None if supplements is None else supplements.hourly_variants
    divisor = None if variants is None else variants.shift_divisor
    if divisor is None or not in_shift:
        return base
    return replace(base, rate=base.monthly / divisor, divisor=divisor)


def rateo(
    parts: tuple[tuple[str, Decimal], ...],
    supplements: TimeSupplements,
    *,
    part_time: bool,
    excluded: tuple[str, ...] = (),
) -> tuple[tuple[str, Decimal], ...]:
    """Return the rateo of the further monthly payments the base includes.

    Returns:
        ``("rateo", monthly * (payments - 12) / 12)``; nothing without
        ``hourly_base_yearly_payments``, or for a part-time worker whose hour
        the CCNL keeps on the monthly pay.
    """
    payments = supplements.hourly_base_yearly_payments
    variants = supplements.hourly_variants
    monthly_only = part_time and variants is not None and variants.part_time_monthly
    if payments is None or monthly_only:
        return ()
    monthly = sum((value for code, value in parts if code not in excluded), Decimal(0))
    return (("rateo", monthly * (payments - 12) / 12),)
