"""The enrolment fee a run charges, in the terms of the fund."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.pension_fund.enrolment.fee.rules import enrolment_fee_due
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.pension_fund.inputs import PensionFundEnrolment
    from ccnl_engine.pension_fund.rules import PensionFundTerms
    from ccnl_engine.period.context.services import RunContext

__all__ = ["fee_inputs", "with_fee"]

_FEE_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def with_fee(
    ctx: RunContext, enrolment: PensionFundEnrolment, terms: PensionFundTerms
) -> PensionFundTerms:
    """Return ``terms`` with the enrolment fee a regular run charges.

    The fee falls in the pay of a month, its regular or termination run;
    an extra-month or adjustment run charges none.

    Returns:
        ``terms`` unchanged in a run that charges no fee.
    """
    if ctx.run_kind not in _FEE_KINDS:
        return terms
    period = ctx.request.employment_period
    due = enrolment_fee_due(
        terms.fund,
        enrolment,
        None if period is None else period.started_on,
        ctx.contract.tctx.competence,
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
