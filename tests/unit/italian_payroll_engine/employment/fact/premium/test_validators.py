"""An unstated second-level premium does not always exclude the guarantee."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.premium.validators import premium_issue
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CHEMICAL = "chimica-farmaceutica-federchimica"
_FOOD = "alimentari-federalimentare"


def _context(slug: str, level: str, premium: bool | None) -> RunContext:
    """Use the March agreement with or without a stated bargaining premium.

    Returns:
        The run context carrying the resolved level and employer facts.
    """
    return build_context(
        PeriodCalculationRequest(
            ccnl_id=slug,
            level_code=level,
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_premium=premium
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("slug", "level", "blocks", "element"),
    [
        (_CHEMICAL, "D1", False, "ELEMENTO_PEREQUATIVO"),
        (_FOOD, "4", True, "MANCATA_CONTRATTAZIONE"),
    ],
)
def test_unknown_premium_explains_whether_the_compensation_is_paid(
    slug: str,
    level: str,
    *,
    blocks: bool,
    element: str,
) -> None:
    """The chemical guarantee defaults to pay; food's guarantee needs the fact."""
    issue = premium_issue(_context(slug, level, None))
    assert issue is not None
    assert issue.code == "second_level_premium_unknown"
    assert issue.fact == "second_level_premium"
    assert issue.capability == "base_salary"
    assert issue.blocks is blocks
    assert issue.status is (
        CalculationStatus.INCOMPLETE if blocks else CalculationStatus.PROVISIONAL
    )
    assert element in issue.message
    text = "leave it out" if blocks else "pay it"
    assert f"the amounts shown {text}" in issue.message
    assert "state EmployerProfile.second_level_premium" in issue.message


@pytest.mark.parametrize("premium", [False, True])
def test_either_explicit_premium_fact_resolves_the_issue(premium: bool) -> None:
    """The employer's yes or no answers the question for either type of guarantee."""
    assert premium_issue(_context(_CHEMICAL, "D1", premium)) is None
    assert premium_issue(_context(_FOOD, "4", premium)) is None


def test_agreement_without_a_guarantee_does_not_need_the_fact() -> None:
    """An ordinary national salary not tied to this premium needs no declaration."""
    assert premium_issue(_context("commercio-confcommercio", "4", None)) is None
