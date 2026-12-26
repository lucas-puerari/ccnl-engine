"""Take the hourly pay a CCNL sets for an intermittent worker."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.compensation.hourly.models import (
    HourlyPay,
    HourlyPercentage,
    PercentageSettlement,
)
from ccnl_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.intermittent.models import IntermittentPay
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.leave.permit.models import PermitRules
    from ccnl_engine.leave.types import LeaveBucket

__all__ = ["intermittent_clause", "with_intermittent_pay", "yearly_payments"]

_RATEI = "RATEI_MENSILITA"

_TWELVE = Decimal(12)
_ZERO = Decimal(0)
_PLACES = Decimal("0.000001")
_CENT = Decimal("0.01")


def intermittent_clause(
    ccnl: CCNL, roles: frozenset[str] | None
) -> IntermittentPay | None:
    """Return the clause that pays this worker by the hour worked.

    Returns:
        ``parameters.intermittent_pay`` for a worker with its role, else
        ``None``.
    """
    rule = ccnl.parameters.intermittent_pay
    return rule if rule is not None and rule.role in (roles or ()) else None


def yearly_payments(ccnl: CCNL, day: date, *, by_hour: bool) -> Decimal:
    """Return the monthly payments a year of the worker is worth.

    Args:
        ccnl: The CCNL, of :func:`with_intermittent_pay` for its worker.
        day: The competence date.
        by_hour: Whether to count the extra months paid with the hours.

    Returns:
        The monthly payments of the CCNL and, when asked, those an hour of
        intermittent work pays as a percentage: 13 for a tredicesima.
    """
    paid = ccnl.parameters.additional_months.value_at(day)
    pay = ccnl.parameters.hourly_pay
    if not by_hour or pay is None:
        return paid
    ratei = (p.rate.value_at(day) for p in pay.percentages if p.code == _RATEI)
    return paid + (_TWELVE * sum(ratei, _ZERO)).quantize(_CENT, ROUND_HALF_UP)


def _service_months(hired_on: date, month: date) -> int:
    """Return the whole months from the hire to the end of ``month``.

    Returns:
        The months completed on its last day, as the permits accrue.
    """
    end = calendar.monthrange(month.year, month.month)[1]
    months = (month.year - hired_on.year) * 12 + month.month - hired_on.month
    return months if end >= hired_on.day else months - 1


def _permit_hours(
    permit: PermitRules, headcount: int, hired_on: date | None, month: date
) -> Decimal:
    """Return the yearly hours of ``permit`` at the seniority of the worker.

    Returns:
        The hours, times the share its new-hire ramp gives.

    Raises:
        MissingRequiredFactError: When the hours go by the seniority and the
            day of the hire is not stated.
    """
    hours = permit.hours_for(headcount, day=month, hired_on=hired_on)
    if permit.ramp is None:
        return hours
    if hired_on is None:
        msg = (
            "the permits paid with the hours of an intermittent worker go by the "
            "months since the hire: Employment.employment_period is not stated"
        )
        raise MissingRequiredFactError(msg, feature="base_salary")
    return hours * permit.ramp.share(hired_on, _service_months(hired_on, month))


def _month_of(bucket: LeaveBucket, leave: LeaveRules | None, hours: Decimal) -> Decimal:
    """Return the units of ``bucket`` a monthly pay is worth.

    Returns:
        The hourly divisor, or the daily one of the ferie for days.
    """
    basis = None if leave is None else leave.termination
    if bucket.unit == "hours" or basis is None or basis.ferie_divisor is None:
        return hours
    return basis.ferie_divisor


def _percentage(
    code: str, description: str, rate: Decimal, day: date, rule: IntermittentPay
) -> HourlyPercentage:
    return HourlyPercentage(
        code=code,
        description=description,
        rate=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=day,
                    valid_until=None,
                    value=rate.quantize(_PLACES, ROUND_HALF_UP),
                ),
            )
        ),
        whole_pay=True,
        settlement=PercentageSettlement.CASH,
        provenance=rule.provenance,
    )


def with_intermittent_pay(
    ccnl: CCNL,
    roles: frozenset[str] | None,
    month: date,
    headcount: int,
    hired_on: date | None,
) -> CCNL:
    """Return ``ccnl`` with the pay of an intermittent worker.

    Args:
        ccnl: The CCNL, with the leave of the worker's own week.
        roles: Roles of the worker.
        month: First day of the competence month.
        headcount: Employees of the firm, for the hours of the permits.
        hired_on: Day of the hire, ``None`` when not stated.

    Returns:
        ``ccnl`` unchanged for any other worker; else a copy that pays by the
        hour with the extra months, the ferie and the permits on the hours,
        twelve monthly payments, no leave accrued and no quota for a holiday
        on a Sunday.  The availability allowance keeps the extra months of
        the CCNL in its base.
    """
    rule = intermittent_clause(ccnl, roles)
    if rule is None:
        return ccnl
    parameters, work = ccnl.parameters, ccnl.work_rules
    paid = parameters.additional_months
    leave = None if work is None else work.leave_rules
    divisor = parameters.hourly_divisor.value_at(month)
    permits = sum(
        (
            _permit_hours(p, headcount, hired_on, month)
            / _month_of(p.bucket, leave, divisor)
            for p in (() if leave is None else leave.permits)
        ),
        _ZERO,
    )
    shares = (
        (
            _RATEI,
            "Ratei delle mensilita aggiuntive",
            (paid.value_at(month) - _TWELVE) / _TWELVE,
        ),
        ("FERIE", "Ferie", rule.ferie_months / _TWELVE),
        (
            "PERMESSI",
            "Permessi retribuiti",
            permits / _TWELVE,
        ),
    )
    hourly = HourlyPay(
        every_worker=True,
        percentages=tuple(
            _percentage(code, name, rate, month, rule)
            for code, name, rate in shares
            if rate > _ZERO
        ),
        provenance=rule.provenance,
    )
    twelve = TimeSeries(
        periods=tuple(
            p.model_copy(update={"value": _TWELVE, "provenance": rule.provenance})
            for p in paid.periods
        )
    )
    return ccnl.model_copy(
        update={
            "parameters": parameters.model_copy(
                update={"hourly_pay": hourly, "additional_months": twelve}
            ),
            "work_rules": None
            if work is None
            else work.model_copy(
                update={
                    "leave_rules": None,
                    "sunday_holidays": None,
                    "intermittent_availability": None
                    if work.intermittent_availability is None
                    else work.intermittent_availability.model_copy(
                        update={"monthly_payments": paid}
                    ),
                }
            ),
        }
    )
