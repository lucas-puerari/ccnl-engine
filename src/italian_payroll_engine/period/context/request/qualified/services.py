"""The pay chain of a qualified worker of the level a training leads to."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.period.context.request.chain.services import base_chain

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["qualified_chain"]


def qualified_chain(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
) -> MonthlyPayChain | None:
    """Return the month of the qualified worker the CCNL compares an apprentice with.

    He has no increment: the CCNL that asks for the comparison leaves the
    training out of the seniority (Chimica affini PMI, 26 July 2016, p. 4).

    Returns:
        The chain of a permanent worker of the level; ``None`` for who is not
        an apprentice, or without an injury clause measured on it.
    """
    work = contract.ccnl.work_rules
    insured = None if work is None else work.insured_absence
    injury = None if insured is None else insured.injury
    if injury is None or not injury.apprentice_as_qualified:
        return None
    if not isinstance(request.contract_type, Apprentice):
        return None
    chain, _ = base_chain(
        replace(request, contract_type=Permanent()), contract, worker_category
    )
    return replace(chain, seniority=Decimal(0))
