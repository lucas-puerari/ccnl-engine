"""The missing-fact issue of an unknown INPS base of other employments.

The unknown base has no upper bound: it can matter to every run whose INPS
rules carry a massimale the worker may be subject to or a 1% threshold.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.base.other_employment.services import (
    other_employers_issue,
)
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CODE = "other_employment_inps_base_unknown"
#: Enrolled in 1990: the massimale does not apply, the 1% threshold does.
_BEFORE_1996 = ContributionHistory(date(1990, 3, 1))
_AFTER_1996 = ContributionHistory(date(2005, 3, 1))


@pytest.mark.parametrize(
    ("history", "base", "reported"),
    [(_AFTER_1996, 0, False), (_BEFORE_1996, 100, False), (_AFTER_1996, 100, True)],
)
def test_only_a_positive_base_subject_to_the_ceiling_needs_other_employments(
    history: ContributionHistory, base: int, reported: bool
) -> None:
    """Without the additional band, only the ceiling can change the €100 run."""
    rules = load_year_rules(2026, TaxSector.INDUSTRIA, 50)
    inps = present(rules.inps).model_copy(update={"employee_additional": None})
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            opening=PeriodState(
                accrual=EmploymentAccrualState(
                    inps_bases=(InpsBaseYtd(2026, Decimal(0), None),)
                )
            ),
            request=SimpleNamespace(contribution_history=history),
            cp=SimpleNamespace(year=2026),
            contract=SimpleNamespace(
                year_rules=rules.model_copy(update={"inps": inps})
            ),
        ),
    )
    issue = other_employers_issue(ctx, Decimal(base))
    if reported:
        assert issue is not None
        assert (issue.code, issue.fact) == (_CODE, "other_employers")
    else:
        assert issue is None
