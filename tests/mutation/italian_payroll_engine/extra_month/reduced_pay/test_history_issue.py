"""Pin the history question at the paying month's hire-date boundary."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.reduced_pay.validators import reduced_pay_issue
from italian_payroll_engine.run.models import PayrollRun

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


@pytest.mark.parametrize(
    ("hire", "prior", "expected"),
    [
        (date(2026, 11, 30), None, True),
        (date(2026, 12, 1), None, False),
        (date(2026, 12, 2), None, False),
        (date(2026, 11, 30), Decimal(0), False),
    ],
)
def test_history_notice_at_start_of_paying_month(
    hire: date, prior: Decimal | None, *, expected: bool
) -> None:
    """School 2007 art. 80(6), p. 73: earlier EUR 50 loss needs history."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            run=PayrollRun.thirteenth(2026, 12),
            employment_period=SimpleNamespace(started_on=hire),
            plan_accrual_days=None,
            thirteenth_reduced_ratei=prior,
        ),
    )
    issue = reduced_pay_issue(request, ccnl)
    assert (issue is not None) is expected
    if issue is not None:
        assert (issue.code, issue.status.value, issue.capability, issue.blocks) == (
            "thirteenth_reduced_pay_history_unknown",
            "provisional",
            "base_salary",
            False,
        )
        assert "PeriodFacts.thirteenth_reduced_ratei" in issue.message
        clause = ccnl.parameters.thirteenth_reduced_pay
        assert clause is not None
        assert issue.source == clause.provenance.location
