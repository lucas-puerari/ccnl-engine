"""The months of apprenticeship each run of a year plan counts.

``Apprentice.months_elapsed`` of a plan counts at ``months_as_of``, or, when
the caller does not date it, at the first month of the plan: 1 January, or
the month of the hire within the year.  Each later run adds the months to
its month, so October pays the band of the months then completed.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.apprentice.rules import on_month
from italian_payroll_engine.employment.change.services import in_force_on, terms_day

if TYPE_CHECKING:
    from italian_payroll_engine.employment.change.services import Timeline
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.run.models import PayrollRun

__all__ = ["employment_on", "plan_apprentice"]


def plan_apprentice(employment: Employment, year: int, run: PayrollRun) -> Employment:
    """Return ``employment`` with the apprenticeship months of ``run``.

    Returns:
        ``employment`` whose apprentice contract counts the months to the
        month of ``run``; any other employment unchanged.
    """
    contract = employment.contract_type
    if not isinstance(contract, Apprentice):
        return employment
    if contract.months_as_of is None:
        period = employment.employment_period
        hired = None if period is None else period.started_on
        start = hired if hired is not None and hired.year == year else date(year, 1, 1)
        contract = replace(contract, months_as_of=start)
    return replace(employment, contract_type=on_month(contract, run.year, run.month))


def employment_on(
    timeline: Timeline, run: PayrollRun, paid_on: date, year: int
) -> Employment:
    """Return the employment a run of a year plan pays.

    Returns:
        The employment of ``timeline`` with the changes up to
        :func:`~italian_payroll_engine.employment.change.services.terms_day`, an
        apprentice with the months of ``run`` (:func:`plan_apprentice`).
    """
    return plan_apprentice(in_force_on(timeline, terms_day(run, paid_on)), year, run)
