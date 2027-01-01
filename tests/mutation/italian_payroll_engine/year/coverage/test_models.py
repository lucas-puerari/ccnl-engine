"""The blocker of a run left out, and when the totals of a year are partial."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.assurance.models import BlockerCode
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.year.coverage.models import (
    PaymentsCoverage,
    UncoveredRun,
)

_PAYMENT = PaymentId(
    PayrollRunId(year=2026, month=1, kind=RunKind.REGULAR), date(2026, 1, 27)
)


@pytest.mark.parametrize(
    ("remediation", "told"),
    [("compute from March", "compute from March"), (None, "starts in March")],
)
def test_the_blocker_names_the_run_and_what_closes_it(
    remediation: str | None, told: str
) -> None:
    """``run_not_computed``, its detail the run; else the reason of the gap."""
    error = MissingRuleError(
        "starts in March",
        as_of=date(2026, 1, 1),
        feature="base_salary",
        remediation=remediation,
    )

    blocker = UncoveredRun.of(_PAYMENT, error).blocker

    assert blocker.code is BlockerCode.RUN_NOT_COMPUTED
    assert (blocker.feature, blocker.detail) == ("base_salary", "2026-01-regular")
    assert blocker.remediation == told


@pytest.mark.parametrize(
    ("assessed", "closed", "uncovered", "partial"),
    [
        ((_PAYMENT,), (), (), False),
        ((_PAYMENT,), (_PAYMENT,), (), True),
        ((_PAYMENT,), (), (_PAYMENT,), True),
        ((), (), (), True),
    ],
    ids=["whole", "closed-before", "left-out", "nothing-computed"],
)
def test_totals_are_partial_when_they_miss_a_run(
    assessed: tuple[PaymentId, ...],
    closed: tuple[PaymentId, ...],
    uncovered: tuple[PaymentId, ...],
    partial: bool,
) -> None:
    """Closed, uncovered or none computed."""
    coverage = PaymentsCoverage(assessed, closed, uncovered)

    assert coverage.is_partial is partial
