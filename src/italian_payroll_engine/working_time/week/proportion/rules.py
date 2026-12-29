"""The increments, the permits and the yearly element of a longer normal week.

Federmeccanica Sez. IV Tit. II art. 6 III: for the discontinuous workers of a
normal week of 44 or 48 hours "ai fini di tutti gli istituti contrattuali si
applica il principio della proporzionalità diretta".  The minimo follows the
``pay_share`` of the week; with ``direct_proportion`` the scatti and the hours
of the permits follow it too, so 104 hours of a 40-hour week are 124.8 of 48.
The elemento perequativo of a year is 582 at 48 hours, from 485.
The ferie stay in weeks and days, longer and paid in the same share.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping
    from decimal import Decimal

    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.compensation.models import CCNLParameters
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.seniority.models import SeniorityIncrements

__all__ = [
    "proportional_changes",
    "proportional_element",
    "proportional_increments",
    "proportional_permits",
    "scaled",
]


def scaled(series: TimeSeries, share: Decimal) -> TimeSeries:
    """Return ``series`` with every value times ``share``.

    Returns:
        The series, each value rounded to the cent.
    """
    periods = tuple(
        p if p.value is None else p.model_copy(update={"value": money(p.value * share)})
        for p in series.periods
    )
    return series.model_copy(update={"periods": periods})


def _amounts(
    amounts: Mapping[str, TimeSeries], share: Decimal
) -> dict[str, TimeSeries]:
    return {code: scaled(series, share) for code, series in amounts.items()}


def proportional_increments(
    increments: SeniorityIncrements, share: Decimal
) -> SeniorityIncrements:
    """Return ``increments`` with the amount of each scatto times ``share``.

    Returns:
        The increments of the longer week, of every level, category and role.
    """
    return increments.model_copy(
        update={
            "amount_by_level": _amounts(increments.amount_by_level, share),
            "amount_by_level_by_category": {
                category: _amounts(amounts, share)
                for category, amounts in increments.amount_by_level_by_category.items()
            },
            "amount_by_level_by_role": {
                role: _amounts(amounts, share)
                for role, amounts in increments.amount_by_level_by_role.items()
            },
        }
    )


def proportional_permits(leave: LeaveRules, share: Decimal) -> LeaveRules:
    """Return ``leave`` with the yearly hours of each permit times ``share``.

    Returns:
        The leave rules whose annual, extra and seniority hours, and the
        figures of a role, are those of the longer week; the ferie are
        unchanged.
    """
    permits = tuple(
        permit.model_copy(
            update={
                "annual_hours": tuple(
                    h.model_copy(update={"hours": h.hours * share})
                    for h in permit.annual_hours
                ),
                "extra_hours": tuple(
                    h.model_copy(update={"hours": h.hours * share})
                    for h in permit.extra_hours
                ),
                "seniority_hours": tuple(
                    h.model_copy(update={"hours": h.hours * share})
                    for h in permit.seniority_hours
                ),
                "raises": tuple(
                    r.model_copy(update={"hours": r.hours * share})
                    for r in permit.raises
                ),
            }
        )
        for permit in leave.permits
    )
    return leave.model_copy(update={"permits": permits})


def proportional_element(
    element: EqualisationElement, share: Decimal
) -> EqualisationElement:
    """Return ``element`` with each of its amounts times ``share``.

    Returns:
        The element of the longer week: the yearly amount, by level too, the
        floor with the pay above the CCNL that ends it, and the welfare.
    """
    amounts = {
        "yearly": element.yearly,
        "floor": element.floor,
        "taper_until": element.taper_until,
        "welfare_yearly": element.welfare_yearly,
    }
    by_level = {
        code: money(amount * share) for code, amount in element.yearly_by_level.items()
    }
    return element.model_copy(
        update={
            "yearly_by_level": by_level,
            **{k: money(v * share) for k, v in amounts.items() if v is not None},
        }
    )


def proportional_changes(params: CCNLParameters, share: Decimal) -> dict[str, object]:
    """Return the parameters a longer week changes in direct proportion.

    Returns:
        The increments and the yearly elements, by field name; no legacy
        element for a CCNL without one.
    """
    changes: dict[str, object] = {
        "seniority_increments": proportional_increments(
            params.seniority_increments, share
        ),
        "equalisation_elements": tuple(
            proportional_element(e, share) for e in params.equalisation_elements
        ),
    }
    if params.equalisation_element is not None:
        changes["equalisation_element"] = proportional_element(
            params.equalisation_element, share
        )
    return changes
