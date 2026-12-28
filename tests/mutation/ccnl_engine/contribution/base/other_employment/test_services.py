"""The missing-fact issue of an unknown INPS base of other employments.

The unknown base has no upper bound: it can matter to every run whose INPS
rules carry a massimale the worker may be subject to or a 1% threshold.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from ccnl_engine.balance.competence.models import EmploymentAccrualState
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.contribution.base.models import InpsBaseYtd
from ccnl_engine.contribution.base.other_employment.services import (
    other_employers_issue,
)
from ccnl_engine.contribution.ceiling.inputs import ContributionHistory
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.period.repositories import BundledKnowledgeRepository
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.integration.ccnl_engine.period.builders import (
    period_request,
)

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import TaxSector
    from ccnl_engine.sector.models import YearRules

_CODE = "other_employment_inps_base_undeclared"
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
def test_an_undeclared_base_is_noticed_whatever_the_history(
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


def _notice(
    base: str = "0.01",
    *,
    known: bool = False,
    ceiling: object = None,
    additional: object = None,
    applies: bool | None = None,
    inps: bool = True,
) -> object:
    """Return the notice of a run whose INPS rules have the bands stated.

    Returns:
        The issue, ``None`` when the run carries none.
    """
    seen: list[int] = []

    def bases(year: int) -> object:
        seen.append(year)
        return SimpleNamespace(other_employers_known=known)

    rules = SimpleNamespace(ceiling=ceiling, employee_additional=additional)
    history = None if applies is None else SimpleNamespace(ivs_ceiling_applies=applies)
    ctx = SimpleNamespace(
        opening=SimpleNamespace(accrual=SimpleNamespace(inps_base=bases)),
        cp=SimpleNamespace(year=2026),
        contract=SimpleNamespace(
            year_rules=SimpleNamespace(inps=rules if inps else None)
        ),
        request=SimpleNamespace(contribution_history=history),
    )
    issue = other_employers_issue(cast("Any", ctx), Decimal(base))
    assert seen == [2026]
    return issue


@pytest.mark.parametrize(
    "facts",
    [
        pytest.param({"ceiling": 1}, id="massimale-history-unknown"),
        pytest.param({"ceiling": 1, "applies": True}, id="massimale-applies"),
        pytest.param({"additional": 1, "applies": False}, id="band-alone"),
    ],
)
def test_the_notice_is_final_and_does_not_block(facts: dict[str, Any]) -> None:
    """One cent of base is enough; the contributions stay on this employment."""
    issue = cast("Any", _notice(**facts))
    assert issue.code == _CODE
    assert issue.capability == "inps_employee"
    assert issue.fact == "other_employers"
    assert issue.status is CalculationStatus.FINAL
    assert issue.blocks is False
    assert "no other employment of 2026" in issue.message


@pytest.mark.parametrize(
    "facts",
    [
        pytest.param({"ceiling": 1, "applies": False}, id="enrolled-before-1996"),
        pytest.param({"ceiling": 1, "known": True}, id="stated"),
        pytest.param({"ceiling": 1, "base": "0"}, id="no-base"),
        pytest.param({"inps": False}, id="no-inps-rules"),
        pytest.param({}, id="no-band"),
    ],
)
def test_a_base_that_changes_nothing_gives_no_notice(facts: dict[str, Any]) -> None:
    """Each condition alone is enough to leave the notice out."""
    assert _notice(**facts) is None
