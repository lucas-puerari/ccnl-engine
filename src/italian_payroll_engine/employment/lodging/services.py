"""The elements of a service lodging the pay chain of a month keeps.

The levels of the porters with a service lodging (Portieri A2, A4, A7, A9)
carry every element of the lodging (``Allowance.lodging``); the stated
:class:`~italian_payroll_engine.employment.lodging.inputs.ServiceLodging` keeps those
of the month:

- the values in kind for the TFR (art. 134 c. 3) while the worker lives in
  the lodging, the heating one only with a central system;
- the heating substitute (EUR 33.96, art. 119 c. 2) in the months of the
  heating period of an unheated lodging or of a non-resident substitute;
  the TFR counts it in place of the heating value (art. 134 c. 4);
- the housing substitute (EUR 123.31, art. 33 c. 2) before the lodging is
  taken;
- for a substitute who does not live with the porter (art. 27 c. 5), EUR
  11.50 a room and the stated value of 40 kWh;
- the stated refund of an autonomous heating (art. 119 c. 3), out of the
  TFR and of the extra months: a refund of expenses.

Without a stated lodging the values in kind are kept and no substitute is
paid.  The substitutes are cash pay: INPS, IRPEF and, as indemnities, the
TFR (art. 2120 c.c.).
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.employment.lodging.inputs import LodgingHeating
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.employment.lodging.inputs import ServiceLodging
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["ENERGY_SUBSTITUTE", "HEATING_REFUND", "lodged_share", "with_lodging"]

#: Code of the stated value of 40 kWh of a non-resident substitute.
ENERGY_SUBSTITUTE = "ENERGIA_SOSTITUTIVA"
#: Code of the stated refund of an autonomous heating.
HEATING_REFUND = "RIMBORSO_RISCALDAMENTO_AUTONOMO"
_ONE, _ZERO = Decimal(1), Decimal(0)


def lodged_share(
    lodging: ServiceLodging, competence: date, employment: EmploymentPeriod | None
) -> Decimal:
    """Return the share of the days employed in the month lived in the lodging.

    The month is prorated to the days employed elsewhere, so the days before
    a hire or after an exit count neither way here.

    Returns:
        1 without a later start, 0 for a non-resident substitute or a start
        after the last day employed, else the days from the start over the
        days employed in the month.
    """
    if lodging.non_resident_rooms is not None:
        return _ZERO
    days = calendar.monthrange(competence.year, competence.month)[1]
    first, last = competence.replace(day=1), competence.replace(day=days)
    if employment is not None:
        first = max(first, employment.started_on)
        last = min(last, employment.ended_on or last)
    start = lodging.lodging_from
    if start is None or start <= first:
        return _ONE
    if start > last:
        return _ZERO
    return Decimal((last - start).days + 1) / Decimal((last - first).days + 1)


def _stated(code: str, description: str, amount: Decimal, tfr: bool) -> Allowance:
    """Return the allowance of an amount the caller states.

    Returns:
        A cash lodging element out of the absence quota: the TFR counts
        an indemnity (``tfr``), not a refund, which no extra month pays and
        a month without pay still owes.
    """
    return Allowance.model_validate({
        "code": code,
        "description": description,
        "monthly": {
            "periods": [
                {"valid_from": "2000-01-01", "valid_until": None, "value": amount}
            ]
        },
        "lodging": "energy_substitute" if tfr else "heating_refund",
        "tfr_relevant": tfr,
        "absence_relevant": False,
        "owed_without_pay": not tfr,
        "months_per_year": None if tfr else 12,
    })


def _heated_by_substitute(lodging: ServiceLodging, competence: date) -> bool:
    """Return whether the heating substitute is due in the month.

    Returns:
        ``True`` in a stated heating month of an unheated lodging or of a
        non-resident substitute.
    """
    resident = lodging.non_resident_rooms is None
    unheated = lodging.heating is LodgingHeating.SUBSTITUTE or not resident
    months = lodging.heating_months or frozenset()
    return unheated and competence.month in months


def _value(
    allowance: Allowance,
    value: Decimal,
    lodging: ServiceLodging,
    share: Decimal,
    competence: date,
) -> Decimal:
    """Return the value of a lodging element in the month, zero to drop it.

    Returns:
        The value of the element kept for the stated lodging.
    """
    kind = allowance.lodging
    if kind in {"housing", "energy"}:
        return value * share
    if kind == "heating":
        return value * share if lodging.heating is LodgingHeating.CENTRAL else _ZERO
    if kind == "probation_housing":
        resident = lodging.non_resident_rooms is None
        return value * (_ONE - share) if resident else _ZERO
    if kind == "heating_substitute":
        due = _heated_by_substitute(lodging, competence)
        return value * (share if lodging.non_resident_rooms is None else _ONE) * due
    return value * (lodging.non_resident_rooms or 0)  # room_substitute


def _extras(lodging: ServiceLodging, share: Decimal) -> list[tuple[Allowance, Decimal]]:
    """Return the stated amounts the month pays.

    Returns:
        The value of 40 kWh of a non-resident substitute and the refund of
        an autonomous heating, in proportion to the month lived in.
    """
    extras: list[tuple[Allowance, Decimal]] = []
    energy = lodging.energy_substitute
    if lodging.non_resident_rooms is not None and energy:
        item = _stated(
            ENERGY_SUBSTITUTE,
            "Indennità sostitutiva dell'energia (art. 27 c. 5)",
            energy,
            True,
        )
        extras.append((item, money(energy)))
    refund = lodging.autonomous_heating_refund
    if lodging.heating is LodgingHeating.AUTONOMOUS and refund:
        item = _stated(
            HEATING_REFUND,
            "Rimborso del riscaldamento autonomo (art. 119 c. 3)",
            refund,
            False,
        )
        extras.append((item, money(refund * share)))
    return extras


def with_lodging(
    chain: MonthlyPayChain,
    lodging: ServiceLodging | None,
    competence: date,
    employment: EmploymentPeriod | None,
) -> MonthlyPayChain:
    """Keep the lodging elements of the month and add the stated amounts.

    Returns:
        ``chain`` with the lodging elements valued for the month, those of
        no value dropped; unchanged without a lodging element, and with the
        values in kind alone without a stated lodging.
    """
    if not any(a.lodging for a, _ in chain.allowances):
        return chain
    share = _ONE
    if lodging is not None:
        share = lodged_share(lodging, competence, employment)
    kept: list[tuple[Allowance, Decimal]] = []
    for allowance, value in chain.allowances:
        if allowance.lodging is None:
            kept.append((allowance, value))
            continue
        if lodging is None:
            amount = value if allowance.in_kind else _ZERO
        else:
            amount = money(_value(allowance, value, lodging, share, competence))
        if amount:
            kept.append((allowance, amount))
    if lodging is not None:
        kept.extend(_extras(lodging, share))
    return replace(chain, allowances=tuple(kept))
