"""The ratei of the year of a termination an equalisation element pays.

Some elements pay the leaver, with the final settlement, not only the
amount of the year before but also "per l'anno solare in corso, i ratei
mensili" (Igiene ambientale art. 2 lett. C c. 13, the C.R.A.; the ERAP
accord of 10 February 2023 for the one "il cui rapporto di lavoro cessi nel
corso dell'anno prima dell'erogazione").  A termination run of such an
element with ``EqualisationElement.termination_ratei`` pays the months of its
own year up to the last day of employment, each with at least
``EqualisationElement.month_min_days`` days, over twelve; the element must have
that year as its competence year (the year before its payment year) and the
employer no second-level bargaining in it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.una_tantum.rules import _months
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["bargained_in", "open_to_contract", "ratei_elements", "ratei_share"]

_MONTHS = Decimal(12)
_ZERO = Decimal(0)


def bargained_in(request: PeriodCalculationRequest, year: int) -> bool:
    """Return whether a stated second-level element covers a day of ``year``.

    Returns:
        ``True`` when an element of the employer is in force on a day of
        ``year``.
    """
    first, last = date(year, 1, 1), date(year, 12, 31)
    return any(
        e.valid_from <= last and (e.valid_until is None or e.valid_until >= first)
        for e in request.employer.second_level_elements
    )


def open_to_contract(
    element: EqualisationElement, request: PeriodCalculationRequest
) -> bool:
    """Return whether the contract of the worker is one ``element`` is owed to.

    Returns:
        ``False`` for a fixed-term worker and an element of the permanent
        staff alone.
    """
    return not (element.permanent_only and isinstance(request.contract_type, FixedTerm))


def ratei_elements(
    elements: Iterable[EqualisationElement],
    request: PeriodCalculationRequest,
    kind: RunKind,
) -> tuple[EqualisationElement, ...]:
    """Return the elements whose ratei of the run's year the run pays.

    Returns:
        For a termination run, the elements with ``termination_ratei``
        whose competence year is the year of the run, the employer stating
        no second-level bargaining in it; nothing for any other run.
    """
    year = request.period_id.year
    if kind is not RunKind.TERMINATION or request.employer.second_level_premium:
        return ()
    if bargained_in(request, year):
        return ()
    return tuple(
        e
        for e in elements
        if e.termination_ratei
        and e.paid_in_year in {None, year + 1}
        and open_to_contract(e, request)
    )


def ratei_share(
    element: EqualisationElement, request: PeriodCalculationRequest
) -> Decimal:
    """Return the share of the run's year served up to the termination.

    Returns:
        The months of the year from the hiring (or 1 January) to the last
        day of employment with at least ``month_min_days`` days, over
        twelve; ``0`` when the employment period or its end is not stated
        or the end falls outside the year.
    """
    period, year = request.employment_period, request.period_id.year
    if period is None or period.ended_on is None or period.ended_on.year != year:
        return _ZERO
    first = max(period.started_on, date(year, 1, 1))
    months = _months(first, period.ended_on, element.month_min_days)
    return Decimal(len(months)) / _MONTHS
