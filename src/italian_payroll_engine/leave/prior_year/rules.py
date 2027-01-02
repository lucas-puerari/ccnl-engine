"""Pay the daily allowance of the ferie from the total of the year before."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.inputs import ferie_days_taken
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.leave.prior_year.models import PriorYearFerieAllowance
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["FERIE_ALLOWANCE", "ferie_allowance", "ferie_allowance_clause"]

#: Code of the allowance that carries the daily amounts of the ferie taken.
FERIE_ALLOWANCE = "ferie_prior_year_allowance"
_NO_CLAUSE = "has no clause that pays the ferie on the allowances of the year before"


def ferie_allowance_clause(ccnl: CCNL) -> PriorYearFerieAllowance | None:
    """Return the clause of the CCNL on the variable pay of the ferie.

    Returns:
        The clause, whatever its first day; ``None`` without one.
    """
    work = ccnl.work_rules
    leave = None if work is None else work.leave_rules
    return None if leave is None else leave.prior_year_allowance


def ferie_allowance(
    ccnl: CCNL, request: PeriodCalculationRequest, competence: date
) -> Decimal:
    """Return the allowance of the days of ferie taken in the run.

    Returns:
        The stated yearly total over the divisor for each day, to the cent;
        zero before the clause, under its minimum, or with no total stated.

    Raises:
        InvalidInputError: When a total is stated for a CCNL without the clause.
    """
    total = request.prior_year_work_allowances
    if total is None:
        return Decimal(0)
    clause = ferie_allowance_clause(ccnl)
    if clause is None:
        msg = f"{ccnl.meta.ccnl_id} {_NO_CLAUSE}"
        raise InvalidInputError(
            msg,
            field="PeriodFacts.prior_year_work_allowances",
            feature="leave",
        )
    daily = total / clause.divisor
    if competence < clause.valid_from or daily < clause.minimum:
        return Decimal(0)
    return money(daily * ferie_days_taken(request.events))
