"""Direct checks of the termination facts that qualify for loyalty twelfths."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.loyalty.cause.rules import _cause_settlement
from italian_payroll_engine.compensation.loyalty.rules import LoyaltySettlement
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)


@pytest.mark.parametrize(
    ("cause", "disciplinary", "case", "pays", "fact"),
    [
        (None, None, None, False, "ended_by"),
        (TerminationCause.DISMISSAL, None, None, False, "disciplinary_dismissal"),
        (TerminationCause.DISMISSAL, True, None, False, None),
        (TerminationCause.DISMISSAL, False, None, True, None),
        (TerminationCause.RESIGNATION, None, None, False, None),
        (TerminationCause.RESIGNATION, None, NaspiCase.ORDINARY, False, None),
        (TerminationCause.RESIGNATION, None, NaspiCase.PROTECTED_MATERNITY, True, None),
        (TerminationCause.DEATH, None, None, False, None),
    ],
)
def test_termination_entitlement(
    cause: TerminationCause | None,
    *,
    disciplinary: bool | None,
    case: NaspiCase | None,
    pays: bool,
    fact: str | None,
) -> None:
    """Only a non-disciplinary dismissal or a protected resignation pays."""
    period = EmploymentPeriod(
        date(2001, 1, 1),
        date(2026, 5, 1),
        ended_by=cause,
        disciplinary_dismissal=disciplinary,
        naspi_case=case,
    )
    found = _cause_settlement(period)
    if pays:
        assert found is None
    elif fact is None:
        assert found == LoyaltySettlement()
    else:
        assert found is not None
        (issue,) = found.issues
        assert (issue.code, issue.fact, issue.capability) == (
            f"loyalty_{fact}_unknown",
            fact,
            "base_salary",
        )
        assert (issue.status, issue.cause, issue.blocks) == (
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            True,
        )
        assert issue.message == (
            "the loyalty award at the end of the employment needs "
            f"EmploymentPeriod.{fact}, which is not stated"
        )
        assert (found.items, found.entries, found.decisions, found.amount) == (
            (),
            (),
            (),
            Decimal(0),
        )
