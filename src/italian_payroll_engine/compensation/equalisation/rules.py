"""The elemento perequativo a run pays, once a year.

A CCNL with an :class:`~.models.EqualisationElement` owes it, with the
regular pay of its month, to the worker in service on 1 January of the
year, for the months of the year before with more than 15 days of service
over twelve.  A termination run of that year before its month pays it with
the final settlement ("all'atto della liquidazione delle competenze"), so a
worker who leaves before June is paid it once.  An element with
``termination_ratei`` also pays a termination run the months of its own
year up to the last day
(:mod:`~italian_payroll_engine.compensation.equalisation.ratei.rules`).

The firm must have no second-level bargaining with economic content:
``EmployerProfile.second_level_premium`` false and no
``EmployerProfile.second_level_elements`` in force in the year before; the
flag not stated, the run leaves out an amount it would pay and names the
missing fact.  The pay above the CCNL of the year before reduces it "fino a
concorrenza": ``PriorYearTaxFacts.pay_above_ccnl`` when the request states
it; otherwise the engine reads it from the individual elements of the run
(``Employment.individual_elements``), each at its monthly amount on 31
December of the year before and the part-time fraction, for each month
served in the year before, and the run names the missing fact.  A run
without the employment period pays none.
It is paid as an ordinary bonus
(:class:`~italian_payroll_engine.variable_pay.inputs.BonusEvent`): in the INPS base,
taxed with the run as income of its year, out of the TFR base.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.equalisation.ratei.rules import (
    bargained_in,
    open_to_contract,
    ratei_elements,
    ratei_share,
)
from italian_payroll_engine.compensation.equalisation.reference.rules import (
    reference_window,
)
from italian_payroll_engine.compensation.equalisation.share.rules import served
from italian_payroll_engine.compensation.individual.rules import monthly_on
from italian_payroll_engine.compensation.seasonal.rules import seasonal_business
from italian_payroll_engine.compensation.una_tantum.rules import _months
from italian_payroll_engine.employer.option.models import (
    GUARANTEE,
    GUARANTEE_CASH,
    GUARANTEE_NOT_DUE,
    GUARANTEE_WELFARE,
)
from italian_payroll_engine.employer.option.rules import option_choice
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.inputs import BonusEvent, WelfareEvent

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "EqualisationOutcome",
    "elements_of",
    "equalisation_outcome",
    "owed_elements",
    "settlement",
]

_MONTHS = Decimal(12)
_ZERO = Decimal(0)


@dataclass(frozen=True, slots=True)
class EqualisationOutcome:
    """What a run does with the elemento perequativo.

    Attributes:
        events: The bonus the run pays, empty when it pays none.
        unknown: The code of the element the run leaves out because the
            employer does not state whether it has second-level bargaining.
        unknown_codes: All such codes when more than one element is due.
    """

    events: tuple[BonusEvent | WelfareEvent, ...] = ()
    unknown: str | None = None
    unknown_codes: tuple[str, ...] = ()


def _payment(
    element: EqualisationElement, request: PeriodCalculationRequest
) -> tuple[int | None, int | None]:
    """Return the only year and the month that pay ``element``.

    Returns:
        ``paid_in_year`` and ``paid_in_month``; for an element that follows a
        platform, the year and month ``platform_month`` months after the one
        of its presentation, no month without a platform.
    """
    after = element.platform_month
    if after is None:
        return element.paid_in_year, element.paid_in_month
    presented = request.employer.platform_presented_on
    if presented is None:
        return None, None
    years, month = divmod(presented.month - 1 + after, 12)
    return presented.year + years, month + 1


def _pays(
    element: EqualisationElement, request: PeriodCalculationRequest, kind: RunKind
) -> bool:
    """Return whether the run of ``request`` is the one that pays ``element``.

    Returns:
        ``True`` for the regular run of its month and a termination run of
        an earlier month of the year.
    """
    month = request.period_id.month
    paid_in_year, paid_in_month = _payment(element, request)
    if paid_in_month is None:
        return False
    _, _, payment_year = reference_window(element, request, kind)
    if paid_in_year not in {None, payment_year}:
        return False
    if element.paid_from_year is not None and payment_year < element.paid_from_year:
        return False
    if element.paid_until_year is not None and payment_year > element.paid_until_year:
        return False
    if kind is RunKind.REGULAR:
        return month == paid_in_month
    return (
        kind is RunKind.TERMINATION
        and (month < paid_in_month or element.reference_from_month is not None)
        and element.settled_on_termination
        and not element.in_service_month_before
        and not element.in_service_payment_month
    )


def _ratio(request: PeriodCalculationRequest) -> Decimal:
    weekly, full = request.weekly_hours, request.full_time_weekly_hours
    if weekly is None or full is None or weekly.value >= full.value:
        return Decimal(1)
    return weekly.value / full.value


def _second_level(
    element: EqualisationElement, request: PeriodCalculationRequest, kind: RunKind
) -> Decimal:
    """Return the second-level pay of the months of the reference period.

    Returns:
        The stated eligible payment, or the monthly elements in force,
        in proportion for a part time under a rule that reads them.
    """
    if element.second_level_paid_fact:
        return request.qualifying_second_level_paid or Decimal(0)
    start, end, _ = reference_window(element, request, kind)
    period = request.employment_period
    if period is not None:
        start, end = max(start, period.started_on), min(end, period.ended_on or end)
    days = [date(y, m, 1) for y, m in _months(start, end, element.month_min_days)]
    monthly = sum(
        (
            e.monthly
            for day in days
            for e in request.employer.second_level_elements
            if e.applies_to(request.level_code, day)
        ),
        Decimal(0),
    )
    return monthly * _ratio(request)


def _above_ccnl(
    request: PeriodCalculationRequest, ccnl: CCNL, share: Decimal
) -> Decimal | None:
    """Return the pay above the CCNL of the year before.

    Returns:
        The stated one, else the individual elements at their amount on 31
        December over ``share``; ``None`` without either.
    """
    above = request.prior_year.pay_above_ccnl
    if above is not None or not request.individual_elements:
        return above
    level = ccnl.level_by_code(request.level_code)
    day = date(request.period_id.year - 1, 12, 31)
    kept = ccnl.parameters.minimum_not_absorbed_from
    monthly = sum(
        (monthly_on(e, level, day, kept) for e in request.individual_elements),
        Decimal(0),
    )
    return monthly * _MONTHS * share * _ratio(request)


def _amount(
    element: EqualisationElement,
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    share: Decimal,
    kind: RunKind,
) -> Decimal:
    """Return the element owed for ``share`` net of the pay above the CCNL.

    Returns:
        The yearly amount times the share of the year served, less the
        individual elements of the run, at their amount on 31 December of
        the year before, paid over the same share, not below zero; an
        element with a floor pays at least the floor while the pay above
        stays within ``taper_until - floor``, then ``taper_until`` less it.
    """
    yearly = element.yearly or element.yearly_by_level.get(request.level_code)
    if yearly is None:
        return Decimal(0)
    scale = share * (_ratio(request) if element.part_time_proportional else 1)
    owed = yearly * scale
    if element.second_level_difference:
        other = _second_level(element, request, kind)
        return money(max(owed - other, Decimal(0)))
    if not element.deduct_individual:
        return money(owed)
    above = _above_ccnl(request, ccnl, share)
    if above is None:
        return money(owed)
    if element.individual_excludes:
        return Decimal(0) if above else money(owed)
    net = owed - above
    if element.floor is not None and element.taper_until is not None:
        net = max(net, min(element.floor * scale, element.taper_until * scale - above))
    return money(max(net, Decimal(0)))


def _second_level_unknown(
    element: EqualisationElement, request: PeriodCalculationRequest
) -> bool:
    """Return whether the firm leaves its second-level pay unstated.

    Returns:
        ``True`` when it does not say whether it has any, or, for an element
        that pays the difference, when it has some and states no amount.
    """
    if element.second_level_paid_fact:
        return False
    employer = request.employer
    if employer.second_level_premium is None:
        return True
    return (
        element.second_level_difference
        and employer.second_level_premium
        and not employer.second_level_elements
    )


def equalisation_outcome(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: RunKind
) -> EqualisationOutcome:
    """Return the elemento perequativo the run pays or leaves out.

    Returns:
        The outcome: the bonus when owed and the firm states no second-level
        bargaining, the code of the element when the firm does not say and
        an amount would be owed. Both the legacy element and any additional
        elements are evaluated independently.
    """
    events: list[BonusEvent | WelfareEvent] = []
    unknowns: list[str] = []
    paid = date(request.period_id.year, request.period_id.month, 1)
    ratei = ratei_elements(elements_of(ccnl), request, kind)
    owed = [(e, served(e, request, kind)) for e in owed_elements(request, ccnl, kind)]
    for element, share in (*owed, *((e, ratei_share(e, request)) for e in ratei)):
        choice = settlement(element, request, ccnl)
        if choice == GUARANTEE_NOT_DUE or not share:
            continue
        welfare = choice == GUARANTEE_WELFARE
        amount = (
            money(element.welfare_yearly * _ratio(request))
            if welfare and element.welfare_yearly
            else _amount(element, request, ccnl, share, kind)
        )
        if not amount:
            continue
        if _second_level_unknown(element, request):
            unknowns.append(element.code)
            continue
        events.append(
            WelfareEvent(paid, amount) if welfare else BonusEvent(paid, amount)
        )
    return EqualisationOutcome(
        tuple(events), unknowns[0] if unknowns else None, tuple(unknowns)
    )


def elements_of(ccnl: CCNL) -> tuple[EqualisationElement, ...]:
    """Return the equalisation elements of ``ccnl``, the legacy one first.

    Returns:
        Every element the CCNL declares.
    """
    legacy = ccnl.parameters.equalisation_element
    return (
        *((legacy,) if legacy is not None else ()),
        *ccnl.parameters.equalisation_elements,
    )


def owed_elements(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: RunKind
) -> tuple[EqualisationElement, ...]:
    """Return the elements the run pays unless second-level pay excludes them.

    Returns:
        The elements of the run's month, the employer stating no
        second-level bargaining in their year; none a seasonal business
        owes only by an agreement it does not state, nor a fixed-term worker
        one of the permanent staff alone.
    """
    return tuple(
        element
        for element in elements_of(ccnl)
        if (
            element.second_level_difference or not request.employer.second_level_premium
        )
        and open_to_contract(element, request)
        and _pays(element, request, kind)
        and not _left_to_agreements(element, request, ccnl)
        and (
            element.second_level_difference
            or not bargained_in(
                request, request.period_id.year - element.bargaining_year_before
            )
        )
    )


def _left_to_agreements(
    element: EqualisationElement, request: PeriodCalculationRequest, ccnl: CCNL
) -> bool:
    """Return whether a seasonal business owes ``element`` only by agreement.

    Returns:
        ``True`` for a seasonal business that does not state how it settles
        the element, but in the sub-sectors its seasonal supplement leaves
        out: the clause gives that supplement in place of the element.
    """
    if not element.local_for_seasonal_business or GUARANTEE in request.employer.options:
        return False
    rule = ccnl.parameters.seasonal_supplement
    apart = () if rule is None else rule.excluded_subsectors
    return request.employer.subsector not in apart and seasonal_business(
        ccnl, request.employer.options
    )


def settlement(
    element: EqualisationElement, request: PeriodCalculationRequest, ccnl: CCNL
) -> str:
    """Return how the employer settles ``element``: cash, welfare or not due.

    Returns:
        The choice of the option ``guarantee_element`` for an element it
        governs, the default of the CCNL when not stated; cash otherwise.
    """
    if not element.employer_option:
        return GUARANTEE_CASH
    declared = ccnl.parameters.employer_options
    stated = request.employer.options
    return option_choice(declared, stated, GUARANTEE) or GUARANTEE_CASH
