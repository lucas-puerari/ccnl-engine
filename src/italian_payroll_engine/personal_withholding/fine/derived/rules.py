"""Fine-only hourly cap from a sourced week or year when no divisor exists."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.personal_withholding.fine.rules import ccnl_cap

if TYPE_CHECKING:
    from italian_payroll_engine.personal_withholding.fine.inputs import (
        DisciplinaryFineEvent,
    )
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms


def derived_fine_cap(
    event: DisciplinaryFineEvent, terms: HourlyTerms
) -> tuple[Decimal, Decimal, SourceLocation, str] | None:
    """Return the fine-only cap, divisor, provenance and declared reading.

    This is not an hourly base for overtime, premiums or absence. An annual
    obligation is divided by twelve; a weekly obligation by 52/12.

    Returns:
        Cap, divisor, clause location and declared reading, or ``None``
        when the contract does not supply the needed facts.
    """
    clause = ccnl_cap(event, terms)
    cap = None if clause is None else clause.rule
    chain = terms.chain
    if cap is None or cap.hours is None or chain is None:
        return None
    location = cap.provenance.location
    if location is None:
        return None
    if cap.derived_weekly_hours is not None:
        divisor = cap.derived_weekly_hours * Decimal(52) / Decimal(12)
        reading = f"weekly hours {cap.derived_weekly_hours} x 52 / 12"
    elif cap.derived_annual_hours is not None:
        divisor = cap.derived_annual_hours / Decimal(12)
        reading = f"annual hours {cap.derived_annual_hours} / 12"
    else:
        return None
    monthly = (
        chain.base
        if cap.of_minimum
        else (chain.base + chain.seniority + chain.allowances_total)
    )
    return (
        money(min(cap.hours, Decimal(4)) * monthly / divisor),
        divisor,
        location,
        reading,
    )
