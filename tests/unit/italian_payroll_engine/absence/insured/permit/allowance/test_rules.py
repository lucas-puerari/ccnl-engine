"""Daily pay used by the medical permit when February pay is missing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.permit.allowance.rules import medical_base
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


def test_medical_base_uses_current_pay_when_prior_pay_is_missing() -> None:
    """INPS circ. 152/2025: RMGG over eight hours, using current pay provisionally."""
    event = DisabilityPermitEvent(
        (), (LeaveHours(date(2026, 3, 2), Decimal(2)),), kind=InsuredPermitKind.MEDICAL
    )
    terms = present(event_context(_req(3, category=WorkerCategory.IMPIEGATO)).insured)
    base, (issue,) = medical_base(event, terms, present(terms.pay))
    # The current EUR 2158.26 plus its thirteenth rateo is divided by 30 days.
    assert base == (Decimal("2158.26") / 30 + Decimal("2158.26") / 360) / 8
    assert (issue.code, issue.fact, issue.status, issue.cause, issue.blocks) == (
        "permit_base_pay_unknown",
        "permit_base_pay",
        CalculationStatus.PROVISIONAL,
        IssueCause.FACT,
        True,
    )
