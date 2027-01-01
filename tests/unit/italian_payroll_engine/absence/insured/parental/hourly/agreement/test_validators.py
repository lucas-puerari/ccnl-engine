"""Direct checks of the local hourly agreement's three states."""

from __future__ import annotations

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.agreement import validators
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause


@pytest.mark.parametrize(
    ("stated", "expected"),
    [
        (False, None),
        (
            None,
            (
                "parental_hourly_agreement_unknown",
                "local_hourly_agreement",
                IssueCause.FACT,
            ),
        ),
        (True, ("parental_hourly_agreement_unmodelled", None, IssueCause.RULE)),
    ],
)
def test_only_an_explicit_absence_of_agreement_applies_the_criterion(
    *,
    stated: bool | None,
    expected: tuple[str, str | None, IssueCause] | None,
) -> None:
    """Unknown and known-but-unmodelled remain different blocking issues."""
    issue = validators.agreement_issue(stated, "hourly_fixture")
    if expected is None:
        assert issue is None
    else:
        assert issue is not None
        assert (issue.code, issue.fact, issue.cause) == expected
        assert (issue.status, issue.capability, issue.blocks) == (
            CalculationStatus.INCOMPLETE,
            "hourly_fixture",
            True,
        )
