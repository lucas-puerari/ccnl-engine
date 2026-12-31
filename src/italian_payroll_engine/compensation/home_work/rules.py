"""The clause of a home worker, the CCNL as it applies and what is refused.

The percentage in place of the thirteenth, the ferie and the holidays is paid
with each run, so the CCNL of a home worker pays twelve months, accrues no
leave and pays no holiday that falls on a Sunday.  Nor has it seniority
increments: the elements of a tariff are listed (Comunicazione art. 54 point 5 b)
and they are not among them.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final, NoReturn

from italian_payroll_engine.compensation.hourly.inclusive.rules import (
    without_indirect_pay,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.inputs import (
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    WelfareEvent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.home_work.models import HomeWorkRules
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "check_home_worker",
    "home_work_clause",
    "reject_home_work",
    "with_home_work",
]

#: Events that do not rest on a monthly pay, a schedule or an hour of the firm.
_PAID_APART: Final = (
    ArrearsEvent,
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
    WelfareEvent,
)


def home_work_clause(ccnl: CCNL, roles: frozenset[str] | None) -> HomeWorkRules | None:
    """Return the clause a home worker is paid with.

    Returns:
        ``parameters.home_work`` for a worker with its role; ``None`` otherwise.
    """
    rules = ccnl.parameters.home_work
    return rules if rules is not None and rules.role in (roles or ()) else None


def with_home_work(ccnl: CCNL, roles: frozenset[str] | None) -> CCNL:
    """Return ``ccnl`` for a home worker.

    Returns:
        ``ccnl`` unchanged for any other worker, else the copy without the pay
        the percentage stands for and without the seniority increments.
    """
    rules = home_work_clause(ccnl, roles)
    if rules is None:
        return ccnl
    found = without_indirect_pay(ccnl, rules.provenance)
    none = SeniorityIncrements(
        cadence_months=12,
        maximum_count=0,
        amount_by_level={},
        provenance=rules.provenance,
    )
    parameters = found.parameters.model_copy(update={"seniority_increments": none})
    return found.model_copy(update={"parameters": parameters})


def reject_home_work(field: str, reason: str) -> NoReturn:
    """Refuse a fact that does not go with the pay of a home worker.

    Args:
        field: Path of the fact.
        reason: Why, with what to state in its place.

    Raises:
        InvalidInputError: Always.
    """
    msg = f"{field}: {reason}"
    raise InvalidInputError(msg, field=field, feature="base_salary")


def check_home_worker(
    request: PeriodCalculationRequest, category: WorkerCategory | None
) -> None:
    """Refuse the facts of a pay a home worker does not have.

    The clause gives the home worker the pay of the operai of the firm by the
    piece: it has no hours, no schedule and no training plan, and what its
    percentages stand for would be paid twice.
    """
    if isinstance(request.contract_type, Apprentice):
        reject_home_work(
            "Employment.contract_type",
            "a home worker is paid the full tariffs of the operai, not the "
            "percentages of an apprenticeship: state Permanent or FixedTerm",
        )
    if category not in {None, WorkerCategory.OPERAIO}:
        reject_home_work(
            "Employment.category",
            "the home workers have the pay of the operai of the firm: state "
            "WorkerCategory.OPERAIO",
        )
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    if hours is not None and (full is None or hours.value != full.value):
        reject_home_work(
            "Employment.weekly_hours",
            "a home worker has no part time, the tariffs pay the work handed "
            "back: leave the hours out",
        )
    holidays = request.paid_holiday_days
    if holidays is not None and holidays.value:
        reject_home_work(
            "PeriodFacts.paid_holiday_days",
            "the percentage paid with each run (home_work.indirect_share) stands "
            "for the holidays of a home worker: leave them out",
        )
    if request.individual_elements:
        reject_home_work(
            "Employment.individual_elements",
            "a home worker has no monthly pay to add them to: state what they "
            "add to the tariffs in HomeWorkFacts.tariff_pay",
        )
    for i, event in enumerate(request.events):
        field = f"PeriodFacts.events[{i}]"
        if isinstance(event, LeaveTakenEvent):
            reject_home_work(
                field,
                "the percentage paid with each run (home_work.indirect_share) "
                "stands for the ferie of a home worker, a LeaveTakenEvent would "
                "pay them twice: leave it out",
            )
        if not isinstance(event, _PAID_APART):
            reject_home_work(
                field,
                f"{type(event).__name__} rests on the hours or on the monthly pay "
                "of the firm, which a home worker does not have, and the clause of "
                "the home work does not say what is owed: the run does not guess it",
            )
