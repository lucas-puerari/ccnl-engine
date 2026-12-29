"""Role supplements paid as a percentage of the pay elements of the month.

A role allowance with a ``percentage_rate`` (Edilizia ANCE caposquadra,
classification p. 103: "una maggiorazione del 10% da computarsi sugli
elementi della retribuzione di cui al punto 3) dell'art. 24") is the rate on
the base salary and the elements it names, and a ``floor_level`` adds a
separate integration up to the elements of that level ("una retribuzione
non inferiore a quella dell'operaio qualificato").
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Allowance

__all__ = ["apprentice_supplements", "counts", "role_supplements"]

type Elements = tuple[tuple[Allowance, Decimal], ...]


def monthly_equivalent(item: Allowance, as_of: date, hours: Decimal) -> Decimal:
    """Return the monthly amount of an element, its hourly rate on ``hours`` added.

    An element paid by the hour (a provincial indennità territoriale di
    settore) has a zero monthly amount; it counts its rate on the monthly
    hours of the CCNL (Edilizia ANCE Allegato A: the hourly pay is the
    monthly amount over 173).

    Returns:
        The monthly amount, plus the rate times ``hours`` when paid by the hour.
    """
    monthly = item.monthly.value_at(as_of)
    if item.hourly is None:
        return monthly
    return monthly + item.hourly.value_at(as_of) * hours


def percentage_supplement(
    allowance: Allowance,
    base: Decimal,
    seniority: Decimal,
    allowances: Elements,
    hourly: tuple[date, Decimal],
) -> tuple[Decimal, Decimal]:
    """Calculate a role supplement from the selected pay elements.

    An element paid by the hour counts its rate on the monthly hours of
    ``hourly`` (:func:`monthly_equivalent`).  The part of the base the clause
    leaves out (``percentage_leaves_out``) bears no supplement.

    Returns:
        The ordinary percentage base and its rounded role supplement.
    """
    as_of, hours = hourly
    own_elements = base + sum(
        value
        + (Decimal(0) if item.hourly is None else item.hourly.value_at(as_of) * hours)
        for item, value in allowances
        if counts(allowance, item)
    )
    if allowance.percentage_include_seniority:
        own_elements += seniority
    # A percentage allowance always states its rate: an integrity check only.
    rate = present(allowance.percentage_rate)  # pragma: no mutate
    left_out = allowance.percentage_leaves_out or Decimal(0)
    return own_elements, money((own_elements - left_out) * rate)


def counts(allowance: Allowance, item: Allowance) -> bool:
    """Return whether the percentage of ``allowance`` counts ``item``.

    Returns:
        ``True`` for a named element, and for an individual one unless the
        percentage leaves individual elements out.
    """
    return item.code in allowance.percentage_base_allowances or (
        allowance.percentage_include_individual and item.individual
    )


def _hours(
    ccnl: CCNL, allowance: Allowance, allowances: Elements, as_of: date
) -> Decimal:
    """Return the monthly hours an element paid by the hour is counted on.

    Returns:
        The hourly divisor of the CCNL when an element the percentage counts
        is paid by the hour, else zero: no CCNL without one needs a divisor.
    """
    if any(
        item.hourly is not None and counts(allowance, item) for item, _ in allowances
    ):
        return ccnl.parameters.hourly_divisor.value_at(as_of)
    return Decimal(0)


def _integration(allowance: Allowance, shortfall: Decimal) -> tuple[Allowance, Decimal]:
    integration = allowance.model_copy(
        update={
            "code": f"{allowance.code}_QUALIFIED_INTEGRATION",
            "description": "Qualified-worker ordinary remuneration integration",
            "percentage_rate": None,
            "percentage_base_allowances": (),
            "floor_level": None,
            "tfr_relevant": True,
        }
    )
    return integration, shortfall


def role_supplements(
    ccnl: CCNL, allowances: Elements, base: Decimal, seniority: Decimal, as_of: date
) -> Elements:
    """Price the percentage role allowances of the month and their integrations.

    The ordinary-pay integration stays apart from the contractual base pay
    and from the special supplement the Art. 24(4) percentage bases name.

    Returns:
        The allowances, each percentage one at its supplement, followed by
        the integration up to its ``floor_level`` when it falls short.
    """
    for index, (allowance, _) in enumerate(allowances):
        if allowance.percentage_rate is None:
            continue
        named = allowance.percentage_base_allowances
        hours = _hours(ccnl, allowance, allowances, as_of)
        own, supplement = percentage_supplement(
            allowance, base, seniority, allowances, (as_of, hours)
        )
        allowances = (
            *allowances[:index],
            (allowance, supplement),
            *allowances[index + 1 :],
        )
        if allowance.floor_level is None:
            continue
        floor = next(lv for lv in ccnl.levels if lv.code == allowance.floor_level)
        floor_elements = floor.base_salary.value_at(as_of) + sum(
            (
                monthly_equivalent(item, as_of, hours)
                for item in floor.fixed_allowances
                if item.code in named
            ),
            start=base * 0,
        )
        shortfall = max(base * 0, floor_elements - own)
        if shortfall:
            allowances = (*allowances, _integration(allowance, shortfall))
    return allowances


def apprentice_supplements(
    ccnl: CCNL, allowances: Elements, base: Decimal, seniority: Decimal, as_of: date
) -> Elements:
    """Price the percentages of an apprentice's own pay, partly paid whole.

    The apprenticeship percentage reduces a supplement as it reduces the
    base salary; a supplement that names an element the apprentice is paid
    whole is the rate on the apprentice's own elements instead (Logistica
    art. 15 on the minimo at the percentage and the whole EPA).

    Args:
        ccnl: The CCNL of the run.
        allowances: Elements at the apprenticeship percentage, or whole.
        base: Base salary at the percentage.
        seniority: Seniority of the apprentice.
        as_of: Day the hourly rates are read on.

    Returns:
        The allowances, each such supplement on the apprentice's own pay.
    """
    whole = {a.code for a, _ in allowances if not a.apprenticeship_pct_relevant}
    return tuple(
        (
            item,
            percentage_supplement(
                item,
                base,
                seniority,
                allowances,
                (as_of, _hours(ccnl, item, allowances, as_of)),
            )[1],
        )
        if item.apprenticeship_pct_relevant
        and whole.intersection(item.percentage_base_allowances)
        else (item, value)
        for item, value in allowances
    )
