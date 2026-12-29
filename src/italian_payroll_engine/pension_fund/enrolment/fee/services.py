"""The service and the enrolment fee of a run, in the terms of the fund."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pension_fund.enrolment.fee.rules import enrolment_fee_due
from italian_payroll_engine.pension_fund.enrolment.service.rules import (
    first_due_month,
    month_number,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
    from italian_payroll_engine.pension_fund.rules import PensionFundTerms
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["fee_inputs", "with_fee"]

_ZERO = Decimal(0)
_FEE_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def with_fee(
    ctx: RunContext, enrolment: PensionFundEnrolment, terms: PensionFundTerms
) -> PensionFundTerms:
    """Return ``terms`` with the enrolment fee a regular run charges.

    The fee falls in the pay of a month, its regular or termination run;
    an extra-month or adjustment run charges none.  A run before the
    minimum service of the fund owes the TFR alone; a hiring not stated
    is a missing fact and the service is taken as completed.

    Returns:
        ``terms`` with the rates at zero before the minimum service,
        with no fee in another run that charges none.
    """
    period = ctx.request.employment_period
    hired = None if period is None else period.started_on
    competence = ctx.contract.tctx.competence
    service = None if period is None else period.uninterrupted_service_started_on
    first_due = first_due_month(terms.fund, service or hired)
    if month_number(competence) < first_due:
        return replace(terms, employer_rate=_ZERO, employee_rate=_ZERO)
    if hired is None and terms.fund.minimum_service_months is not None:
        terms = replace(terms, service_unknown=True)
    if ctx.run_kind not in _FEE_KINDS:
        return terms
    due = enrolment_fee_due(
        terms.fund,
        enrolment,
        hired,
        competence,
        first_due,
    )
    return replace(terms, fee=due)


def fee_inputs(terms: PensionFundTerms) -> dict[str, Decimal]:
    """Return the inputs of the decision for the fee the run charges.

    Returns:
        The two shares, or nothing when the run charges no fee.
    """
    fee = terms.fee
    if not (fee.employer or fee.employee):
        return {}
    return {
        "enrolment_fee_employer": fee.employer,
        "enrolment_fee_employee": fee.employee,
    }
