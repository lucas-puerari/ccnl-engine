"""Rewrite one element of a provincial table into the model a pay path reads.

An hourly or monthly allowance becomes an
:class:`~italian_payroll_engine.compensation.models.Allowance` of the level, a daily
allowance a
:class:`~italian_payroll_engine.compensation.presence.models.DailyPresenceAllowance`,
a fund rate a :class:`~italian_payroll_engine.fund.health.models.ContractualFund`.
The share of an allowance the employer states owed
(``EmployerProfile.territorial_shares``) scales its amounts.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.fund.health.models import ContractualFund, FundAmount
from italian_payroll_engine.territorial.absence.rules import less_absences

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.territorial.models import TerritorialElement

__all__ = [
    "allowance_of",
    "daily_of",
    "element_series",
    "fund_of",
    "in_force",
    "shared",
]

_MONTHS = 12


def in_force(series: Iterable[TimeSeries | None], day: date) -> bool | None:
    """Whether the element of ``series`` has a value on ``day``.

    Returns:
        ``True`` when every series has a value on the day, ``False`` when
        one is ``not_applicable`` then, ``None`` when one has no value (it
        starts later or has a missing or unknown gap).
    """
    periods = [s.period_at(day) for s in series if s is not None]
    if any(
        p is not None and p.gap_kind is SalaryGapKind.NOT_APPLICABLE for p in periods
    ):
        return False
    if any(p is None or p.value is None for p in periods):
        return None
    return True


def element_series(element: TerritorialElement, level_code: str) -> TimeSeries | None:
    """Return the amounts of ``element`` for the level, or its employer rate.

    Returns:
        The employer rate of a fund, else the amount of the level; ``None``
        when the element sets none for it.
    """
    if element.kind == "fund_rate":
        return element.employer_rate
    return element.amount_for(level_code)


def shared(series: TimeSeries, share: Decimal | None) -> TimeSeries:
    """Return ``series`` times the share of it the employer states owed.

    Returns:
        ``series`` unchanged without a share or at a share of one, else
        each value times ``share``, unrounded: an hourly rate keeps its
        precision until the hours multiply it.
    """
    if share is None or share == 1:
        return series
    return TimeSeries(
        periods=tuple(
            p if p.value is None else p.model_copy(update={"value": p.value * share})
            for p in series.periods
        )
    )


def allowance_of(
    element: TerritorialElement,
    series: TimeSeries,
    table: str,
    absent_days: Decimal,
) -> Allowance:
    """Return the allowance of the level an hourly or monthly element pays.

    Returns:
        The allowance, less the days of absence its clause deducts.
    """
    series = less_absences(element.absence_day_divisor, series, absent_days)
    hourly = element.kind == "hourly_allowance"
    zero = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=series.periods[0].valid_from,
                valid_until=None,
                value=Decimal(0),
            ),
        )
    )
    allowance = Allowance(
        code=element.code,
        description=f"{element.description} ({table})",
        monthly=zero if hourly else series,
        hourly=series if hourly else None,
        month_hours_cap=element.month_hours_cap,
        months_per_year=None if element.extra_months else _MONTHS,
        tfr_relevant=element.tfr_relevant,
        territorial=element.percentage_base,
        hourly_percentage_bases=element.hourly_percentage_bases,
        # Its days of absence are taken off already: no daily quota of an
        # absence deducts it again.
        absence_relevant=element.absence_day_divisor is None,
        provenance=element.provenance,
    )
    declared = element.apprenticeship_pct_relevant
    if declared is None:
        return allowance
    return allowance.model_copy(update={"apprenticeship_pct_relevant": declared})


def daily_of(element: TerritorialElement, series: TimeSeries) -> DailyPresenceAllowance:
    """Return the daily presence allowance a daily element pays.

    Returns:
        The allowance of each day of its kind.
    """
    return DailyPresenceAllowance(
        code=element.code,
        description=element.description,
        rate=series,
        day_kind=element.day_kind,
        tfr_relevant=element.tfr_relevant,
        provenance=element.provenance,
    )


def fund_of(
    element: TerritorialElement, series: TimeSeries, inps_base_share: Decimal
) -> ContractualFund:
    """Return the contractual fund a fund-rate element owes.

    ``inps_base_share`` is the share of its shares the INPS base takes
    (``CCNLParameters.cassa_edile_inps_base_share``), unless the element
    states its own.

    Returns:
        The fund at the employer rate and, when stated, the worker rate.
    """
    employee = element.employee_rate
    return ContractualFund(
        code=element.code,
        description=element.description,
        categories=element.categories,
        rate_allowances=element.rate_allowances,
        rate_individual=element.rate_individual,
        floor=element.floor,
        employer=FundAmount(rate=series),
        employee=None if employee is None else FundAmount(rate=employee),
        extra_months=element.extra_months,
        inps_base_share=(
            inps_base_share
            if element.inps_base_share is None
            else element.inps_base_share
        ),
        solidarity_rate=element.solidarity_rate,
        provenance=element.provenance,
    )
