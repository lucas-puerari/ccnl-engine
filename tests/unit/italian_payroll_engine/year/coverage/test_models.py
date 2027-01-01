"""A run of a year left out because its pay rules are not in force."""

from __future__ import annotations

import pickle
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


def _error(remediation: str | None) -> MissingRuleError:
    return MissingRuleError(
        "the rule starts on 2026-03-01",
        as_of=date(2026, 1, 1),
        feature="base_salary",
        ruleset="anas",
        remediation=remediation,
    )


def test_the_blocker_names_the_run_and_the_rule() -> None:
    """The blocker is ``run_not_computed`` on the rule, detail the run id."""
    blocker = UncoveredRun.of(_PAYMENT, _error("compute from 2026-03-01")).blocker

    assert blocker.code is BlockerCode.RUN_NOT_COMPUTED
    assert blocker.feature == "base_salary"
    assert blocker.detail == "2026-01-regular"
    assert blocker.remediation == "compute from 2026-03-01"


def test_without_a_remediation_the_blocker_tells_why() -> None:
    """An error with no remediation explains the gap instead."""
    blocker = UncoveredRun.of(_PAYMENT, _error(None)).blocker

    assert blocker.remediation == "the rule starts on 2026-03-01"


@pytest.mark.parametrize("gap_kind", [None, "declared_gap"])
def test_the_error_is_rebuilt_from_the_fields(gap_kind: str | None) -> None:
    """The run carries the error a run of its date raises, as plain fields."""
    original = MissingRuleError(
        "the rule starts on 2026-03-01",
        as_of=date(2026, 1, 1),
        feature="base_salary",
        ruleset="anas",
        remediation="compute later",
        gap_kind=gap_kind,
    )
    error = UncoveredRun.of(_PAYMENT, original).error

    assert isinstance(error, MissingRuleError)
    assert error.as_of == date(2026, 1, 1)
    assert error.feature == "base_salary"
    assert error.ruleset == "anas"
    assert error.gap_kind == gap_kind
    assert str(error) == str(original)


def test_a_run_left_out_is_a_value() -> None:
    """Equal fields, equal runs; a pickled run comes back equal."""
    run = UncoveredRun.of(_PAYMENT, _error("compute later"))

    assert run == UncoveredRun.of(_PAYMENT, _error("compute later"))
    assert pickle.loads(pickle.dumps(run)) == run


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
