"""The CCNL of a part-time worker with the pay its clauses add.

Both clauses are a share of the monthly pay, which the run already proportions to
the weekly hours: the hours of the permits over those of twelve months, the premium
of the weekend.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.week.long.rules import long_week_bands

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.part_time.models import (
        PermitIndemnity,
        WeekendPartTime,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_part_time_pay"]

_MONTHS = 12
_ZERO = Decimal(0)


def with_part_time_pay(
    ccnl: CCNL, request: PeriodCalculationRequest, competence: date
) -> CCNL:
    """Return ``ccnl`` with the pay its clauses add to a part time.

    Returns:
        ``ccnl`` itself for a full time and without such clauses.
    """
    rules = ccnl.work_rules
    clauses = None if rules is None else rules.part_time_pay
    if clauses is None or part_time_ratio(request) is None:
        return ccnl
    if clauses.permit_indemnity is not None:
        ccnl = _with_indemnity(ccnl, clauses.permit_indemnity, request, competence)
    weekend = clauses.weekend
    if weekend is not None and weekend.role in request.held_roles:
        ccnl = _with_weekend(ccnl, weekend, present(request.weekly_hours).value)
    return ccnl


def _with_indemnity(
    ccnl: CCNL,
    clause: PermitIndemnity,
    request: PeriodCalculationRequest,
    competence: date,
) -> CCNL:
    """Return ``ccnl`` paying the permits of the worker in place of the hours.

    Returns:
        ``ccnl`` itself for who takes the hours or has none.
    """
    rules = present(ccnl.work_rules)
    leave = rules.leave_rules
    if leave is None or clause.rest_role in request.held_roles:
        return ccnl
    period, week = request.employment_period, request.full_time_weekly_hours
    hours = sum(
        (
            permit.hours_for(
                request.employer.headcount.value,
                present(week).value,
                request.employer.subsector,
                day=competence,
                roles=request.held_roles,
                hired_on=None if period is None else period.started_on,
            )
            for permit in leave.permits
            if permit.bucket is clause.bucket
        ),
        _ZERO,
    )
    if not hours:
        return ccnl
    divisor = ccnl.parameters.hourly_divisor.value_at(competence)
    line = _share(clause, hours / (divisor * _MONTHS)).model_copy(
        update={
            "months_per_year": _MONTHS,
            "absence_relevant": False,
            "indemnity_relevant": False,
        }
    )
    kept = tuple(p for p in leave.permits if p.bucket is not clause.bucket)
    work = rules.model_copy(
        update={"leave_rules": leave.model_copy(update={"permits": kept})}
    )
    return _paying(ccnl.model_copy(update={"work_rules": work}), line)


def _with_weekend(ccnl: CCNL, clause: WeekendPartTime, weekly: Decimal) -> CCNL:
    """Return ``ccnl`` with the premium and the bands of the weekend.

    Returns:
        The CCNL whose levels pay the premium on the month of ``weekly`` hours.
    """
    past = max(weekly - clause.long_week_hours, _ZERO) / weekly
    line = _share(clause, clause.rate + clause.long_week_rate * past).model_copy(
        update={"percentage_base_allowances": clause.base_allowances}
    )
    rules = present(ccnl.work_rules)
    supplements = present(rules.time_supplements)
    works = {band.work for band in clause.supplement_bands}
    own = {
        "overtime_bands": long_week_bands(
            supplements.overtime_bands, clause.overtime_bands
        ),
        "supplement_bands": (
            *(
                b
                for b in supplements.supplement_bands
                if b.added or b.work not in works
            ),
            *clause.supplement_bands,
        ),
    }
    work = rules.model_copy(
        update={"time_supplements": supplements.model_copy(update=own)}
    )
    return _paying(ccnl.model_copy(update={"work_rules": work}), line)


def _share(clause: PermitIndemnity | WeekendPartTime, rate: Decimal) -> Allowance:
    """Return the monthly allowance of ``rate`` of the pay of the month.

    Returns:
        A share of the minimo, the seniority and the individual elements, out of
        the TFR.
    """
    zero = ValidityPeriod(valid_from=date.min, valid_until=None, value=_ZERO)
    return Allowance(
        code=clause.code,
        description=clause.description,
        monthly=TimeSeries(periods=(zero,)),
        percentage_rate=rate,
        percentage_include_seniority=True,
        tfr_relevant=False,
        provenance=clause.provenance,
    )


def _paying(ccnl: CCNL, line: Allowance) -> CCNL:
    levels = tuple(
        level.model_copy(update={"fixed_allowances": (*level.fixed_allowances, line)})
        for level in ccnl.levels
    )
    return ccnl.model_copy(update={"levels": levels})
