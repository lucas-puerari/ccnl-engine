"""The opening INPS base from a stated current-year other-employment fact."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def stated_opening(request: PeriodCalculationRequest) -> PeriodState:
    """Return the opening state with the stated base of other employers.

    Returns:
        ``opening_state``, with the INPS base of other employments of
        ``current_year`` when it is of the competence year.
    """
    return with_other_employers(
        request.opening_state, request.current_year, request.period_id.year
    )


def with_other_employers(
    state: PeriodState, facts: CurrentYearTaxFacts | None, year: int
) -> PeriodState:
    """State the competence-year INPS base without changing cash-year tax facts.

    Returns:
        The state with the declared base, or the unchanged state for another year.
    """
    if facts is None or facts.tax_year != year:
        return state
    accrual = state.accrual
    base = accrual.inps_base(year).stating_other_employers(
        facts.other_employment_inps_base
    )
    return replace(state, accrual=accrual.with_inps_base(base))
