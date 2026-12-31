"""Direct checks of overrun notices and payroll total composition."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.overrun.results import OverrunSurcharge
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.total.handlers import _EventTotals


def _issue(code: str) -> CalculationIssue:
    """Use a distinct condition notice for the order checks.

    Returns:
        The non-blocking notice with the provided code.
    """
    return CalculationIssue(
        code=code,
        message="Condition notice",
        capability="base_salary",
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def test_adding_a_notice_preserves_the_original_surcharge() -> None:
    """The new issue is appended to a copy, keeping the payment unchanged."""
    first, second = _issue("first"), _issue("second")
    surcharge = OverrunSurcharge(
        amount=Decimal(17), issues=(first,), taxed=(True, False, True)
    )
    assert surcharge.with_notice(second) == OverrunSurcharge(
        amount=Decimal(17), issues=(first, second), taxed=(True, False, True)
    )
    assert surcharge.issues == (first,)


@pytest.mark.parametrize("pays", [False, True])
def test_totals_keep_previous_issues_and_the_surcharge_notice(*, pays: bool) -> None:
    """A 17 surcharge changes only INPS and IRPEF; a notice alone changes neither."""
    prior, new = _issue("prior"), _issue("new")
    decision = CalculationDecision(
        capability="base_salary",
        status=CalculationStatus.FINAL,
        reason_code="surcharge",
        rule="fixture/surcharge",
        rule_version="1",
        amount=Decimal(17),
    )
    totals = _EventTotals(
        Decimal(100), Decimal(200), Decimal(300), *(Decimal(0),) * 4, issues=(prior,)
    )
    surcharge = OverrunSurcharge(
        amount=Decimal(17 if pays else 0),
        taxed=(True, False, True),
        issues=(new,),
        decisions=(decision,) if pays else (),
    )
    found = surcharge.added_to(totals)
    expected = (
        (Decimal(117), Decimal(200), Decimal(317))
        if pays
        else (Decimal(100), Decimal(200), Decimal(300))
    )
    assert (found.inps_base, found.tfr_base, found.irpef_base) == expected
    assert found.issues == (prior, new)
    assert found.decisions == ((decision,) if pays else ())
    assert totals.issues == (prior,)
