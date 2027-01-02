"""Which workers a contractual fund covers on the day of a run."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.fund.contractual.policies import falls_short
from italian_payroll_engine.fund.health.fixed_term.rules import opted_in_fixed_term

if TYPE_CHECKING:
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["covers_worker", "excluded", "owes_element_alone"]


def covers_worker(
    fund: ContractualFund,
    request: PeriodCalculationRequest,
    category: WorkerCategory | None,
    level_code: str,
    day: date,
) -> bool:
    """Return whether ``fund`` covers the worker of ``request`` on ``day``.

    Returns:
        True when the category, the level and the contract are covered.
    """
    if fund.categories is not None and category not in fund.categories:
        return False
    if fund.levels is not None and level_code not in fund.levels:
        return False
    return not excluded(fund, request, day)


def owes_element_alone(
    fund: ContractualFund,
    request: PeriodCalculationRequest,
    category: WorkerCategory | None,
    level_code: str,
    day: date,
) -> bool:
    """Return whether the worker has the element of ``fund`` but not the fund.

    Returns:
        True for a fixed term only too short for a fund whose element is owed to
        every worker (``alternative_short_terms``), unless the employer pays it.
    """
    if fund.alternative_short_terms is None or not _too_short(fund, request, day):
        return False
    if fund.code in (request.employer.contractual_funds or ()):
        return False
    any_term = fund.model_copy(update={"minimum_fixed_term_months": None})
    return covers_worker(any_term, request, category, level_code, day)


def excluded(
    fund: ContractualFund, request: PeriodCalculationRequest, day: date
) -> bool:
    """Return whether the fund leaves the worker of the run out.

    A permanent-only fund leaves out the other contracts but a fixed term
    enrolled on the worker's request (:func:`opted_in_fixed_term`), a fund of
    ``provinces`` the work elsewhere or unstated, one with a scope the other
    employers and contracts
    (:class:`~italian_payroll_engine.fund.health.coverage.models.FundScope`); a fixed
    term whose stated end comes before ``minimum_fixed_term_months``, a
    part-timer below ``minimum_weekly_hours`` and, for a fund that
    ``excludes_probation``, a month starting within the probation are left out
    too (the month it ends in, for a fund with ``late_entry_whole``, is
    covered, but not for who leaves before it ends), the months counted within
    the year of the run with ``fixed_term_months_in_year`` and those first agreed
    with ``first_term_alone``.  A fixed term without an end is covered.

    Returns:
        True when the worker is not covered.
    """
    if fund.excludes_contract(request.contract_type) and not opted_in_fixed_term(
        fund, request.contract_type, request.employment_period, request.fund_opt_ins
    ):
        return True
    elsewhere = (
        fund.provinces is not None and request.work_province not in fund.provinces
    )
    if elsewhere or not fund.in_scope(request.employer, request.contract_type):
        return True
    hours, minimum = request.weekly_hours, fund.minimum_weekly_hours
    if minimum is not None and hours is not None and Decimal(hours.value) < minimum:
        return True
    period = request.employment_period
    if (
        fund.excludes_probation
        and period is not None
        and period.probation_until is not None
        and day < _covered_from(fund, period.probation_until, period.ended_on)
    ):
        return True
    return _too_short(fund, request, day)


def _too_short(
    fund: ContractualFund, request: PeriodCalculationRequest, day: date
) -> bool:
    """Return whether the fixed term of the run is shorter than the fund asks.

    Returns:
        ``False`` for a fund without a minimum, for another contract and for a
        term without an end.
    """
    contract, period = request.contract_type, request.employment_period
    months = fund.minimum_fixed_term_months
    if months is None or not isinstance(contract, FixedTerm) or period is None:
        return False
    first = contract.first_term_ends_on if fund.first_term_alone else None
    start, end = period.started_on, first or period.ended_on
    if end is None:
        return False
    if fund.fixed_term_months_in_year:
        start, end = max(start, date(day.year, 1, 1)), min(end, date(day.year, 12, 31))
    return falls_short(start, end, months, over=fund.fixed_term_over_months)


def _covered_from(
    fund: ContractualFund, probation_until: date, ended_on: date | None
) -> date:
    """Return the day from which a run covers a worker after the prova.

    Returns:
        The day after ``probation_until``, or the first of its month for a
        fund with ``late_entry_whole`` when the employment does not end before
        that day.
    """
    entered = probation_until + timedelta(days=1)
    if ended_on is not None and ended_on < entered:
        return entered
    return entered.replace(day=1) if fund.late_entry_whole else entered
