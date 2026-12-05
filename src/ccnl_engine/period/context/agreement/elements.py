"""The pay elements a run adds to or removes from the CCNL of its level.

Provincial and second-level elements the employer replaces, the worker's
individual elements, the employer's second-level elements and rates and the
commission pay, applied in this order at the competence date.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.individual.rules import with_individual_elements
from ccnl_engine.compensation.provincial_element.services import (
    without_replaced_elements,
)
from ccnl_engine.compensation.second_level.rules import with_second_level_elements
from ccnl_engine.period.context.agreement.commission import with_commission_pay
from ccnl_engine.working_time.supplement.employer.rules import with_second_level_rates

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_pay_elements"]


def with_pay_elements(
    ccnl: CCNL, request: PeriodCalculationRequest, competence: date
) -> tuple[CCNL, tuple[str, ...], tuple[str, ...]]:
    """Return ``ccnl`` with the pay elements of the run's employer and worker.

    Returns:
        The CCNL and the codes of the provincial elements and of the
        second-level premiums whose force is not known.
    """
    employer = request.employer
    level_code = request.level_code
    ccnl, provincial_unknown = without_replaced_elements(
        ccnl,
        level_code,
        "provincial_element",
        employer.provincial_pay_element,
        competence,
    )
    ccnl, premium_unknown = without_replaced_elements(
        ccnl,
        level_code,
        "second_level_premium",
        employer.second_level_premium,
        competence,
    )
    ccnl = with_individual_elements(
        ccnl, level_code, request.individual_elements, competence
    )
    ccnl = with_second_level_elements(
        ccnl, level_code, employer.second_level_elements, competence
    )
    ccnl = with_commission_pay(ccnl, request, competence)
    ccnl = with_second_level_rates(
        ccnl, level_code, employer.second_level_rates, competence
    )
    return ccnl, provincial_unknown, premium_unknown
