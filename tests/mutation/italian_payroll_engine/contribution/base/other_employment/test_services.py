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
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.types import present
from tests.integration.italian_payroll_engine.period.builders import (
    period_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sector.models import YearRules

_CODE = "other_employment_inps_base_unknown"
#: Enrolled in 1990: the massimale does not apply, the 1% threshold does.
_BEFORE_1996 = ContributionHistory(date(1990, 3, 1))
_AFTER_1996 = ContributionHistory(date(2005, 3, 1))


def _facts(
    history: ContributionHistory | None, other_employers: Decimal | None
) -> dict[str, str | None]:
    """Return the fact each issue of January names, keyed by issue code.

    Returns:
        The issues of the run opened with ``other_employers`` stated.
    """
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            inps_bases=(InpsBaseYtd(2026, Decimal(0), other_employers),)
        )
    )
    result = calculate_period(
        period_request(1, opening=opening, contribution_history=history),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return {issue.code: issue.fact for issue in result.issues}


@pytest.mark.parametrize(
    "history",
    [None, _BEFORE_1996, _AFTER_1996],
    ids=["history_unknown", "before_1996", "after_1996"],
)
def test_an_unknown_base_is_reported_whatever_the_history(
    history: ContributionHistory | None,
) -> None:
    """The 1% threshold applies to every history; the massimale from 1996."""
    assert _facts(history, None)[_CODE] == "other_employers"


def test_a_stated_base_is_not_reported() -> None:
    """Zero states that there is no other employment."""
    assert _CODE not in _facts(_AFTER_1996, Decimal(0))


def test_a_domestic_run_reads_no_base_of_other_employments() -> None:
    """Domestic contributions are per hour, without massimale or threshold."""
    result = calculate_period(
        period_request(
            1,
            ccnl="lavoro-domestico-non-convivente",
            level="B",
            weekly_hours=25,
            contributable_hours=Decimal(108),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert _CODE not in {issue.code for issue in result.issues}


class _NoBandRepository(BundledKnowledgeRepository):
    """Bundled rules of a year without massimale and without the 1% band."""

    def load_year_rules(
        self, year: int, sector: TaxSector, num_employees: int
    ) -> YearRules:
        """Return the bundled year rules without massimale and 1% rule.

        Returns:
            The year rules.
        """
        rules = super().load_year_rules(year, sector, num_employees)
        assert rules.inps is not None
        inps = rules.inps.model_copy(
            update={"ceiling": None, "employee_additional": None}
        )
        return rules.model_copy(update={"inps": inps})


def test_rules_without_massimale_or_band_read_no_other_base() -> None:
    """Without a massimale or a 1% band, other employments change nothing."""
    result = calculate_period(
        period_request(1, contribution_history=_AFTER_1996),
        repo=_NoBandRepository(),
        resolver=bundled_policies(),
    )
    states = {
        d.inputs.get("ivs_ceiling")
        for d in result.decisions
        if "ivs_ceiling" in d.inputs
    }

    assert _CODE not in {issue.code for issue in result.issues}
    assert states == {"not_applied"}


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
