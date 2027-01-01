"""The missing-fact issue of an unknown INPS base of other employments.

The unknown base has no upper bound: it can matter to every run whose INPS
rules carry a massimale the worker may be subject to or a 1% threshold.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.base.other_employment.services import (
    other_employers_issue,
)
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.types import present
from tests.integration.italian_payroll_engine.period.builders import period_request

_CODE = "other_employment_inps_base_unknown"
#: Enrolled in 1990: the massimale does not apply, the 1% threshold does.
_BEFORE_1996 = ContributionHistory(date(1990, 3, 1))
_AFTER_1996 = ContributionHistory(date(2005, 3, 1))


@pytest.mark.parametrize(
    ("history", "base", "has_additional", "other_base", "reported"),
    [
        pytest.param(_AFTER_1996, 0, False, None, False, id="no-period-base"),
        pytest.param(_BEFORE_1996, 100, False, None, False, id="no-eligible-rule"),
        pytest.param(_AFTER_1996, 100, False, None, True, id="ceiling-only"),
        pytest.param(_BEFORE_1996, 100, True, None, True, id="additional-band-only"),
        pytest.param(_AFTER_1996, 100, True, Decimal(0), False, id="known-zero"),
    ],
)
def test_other_employers_issue_requires_an_unknown_base_that_can_change_inps(
    history: ContributionHistory,
    base: int,
    has_additional: bool,
    other_base: Decimal | None,
    reported: bool,
) -> None:
    """Either the ceiling or the additional band can make the result incomplete."""
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            inps_bases=(InpsBaseYtd(2026, Decimal(0), other_base),)
        )
    )
    request = period_request(month=3, opening=opening, contribution_history=history)
    ctx = build_context(request, bundled_repository(), bundled_policies())
    if not has_additional:
        rules = ctx.contract.year_rules
        inps = present(rules.inps).model_copy(update={"employee_additional": None})
        ctx = replace(
            ctx,
            contract=replace(
                ctx.contract, year_rules=rules.model_copy(update={"inps": inps})
            ),
        )
    issue = other_employers_issue(ctx, Decimal(base))
    if reported:
        assert issue is not None
        assert (issue.code, issue.fact) == (_CODE, "other_employers")
        assert issue.capability == "inps_employee"
        assert issue.status is CalculationStatus.INCOMPLETE
    else:
        assert issue is None
