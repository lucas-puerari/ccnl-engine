"""Direct checks of the career notice on the loyalty award."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.compensation.loyalty import services
from italian_payroll_engine.compensation.loyalty.rules import LoyaltySettlement
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_QD = WorkerCategory.QUADRO


@pytest.fixture
def context() -> RunContext:
    """Use a career award for a level eligible for the notice.

    Returns:
        The regular context with the career unstated.
    """
    request = _req(4, slug="bcc-credito-cooperativo", level="QD3", category=_QD)
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("basis", "levels", "level", "category", "career", "kind", "expected"),
    [
        ("career", ("QD3",), "QD3", _QD, None, RunKind.REGULAR, True),
        ("career", (), "QD3", _QD, None, RunKind.REGULAR, True),
        ("career", (), "QD3", _QD, 0, RunKind.REGULAR, False),
        ("career", ("QD3",), "QD2", _QD, None, RunKind.REGULAR, False),
        (
            "career",
            ("QD3",),
            "QD3",
            WorkerCategory.IMPIEGATO,
            None,
            RunKind.REGULAR,
            False,
        ),
        ("career", ("QD3",), "QD3", _QD, None, RunKind.TERMINATION, False),
        ("actual", ("QD3",), "QD3", _QD, None, RunKind.REGULAR, False),
        (None, ("QD3",), "QD3", _QD, None, RunKind.REGULAR, False),
    ],
)
def test_only_an_eligible_career_award_needs_the_fact(
    context: RunContext,
    basis: str | None,
    levels: tuple[str, ...],
    level: str,
    category: WorkerCategory,
    career: int | None,
    kind: RunKind,
    *,
    expected: bool,
) -> None:
    """The notice applies only when career months, including zero, are missing."""
    ccnl = context.contract.ccnl
    clause = ccnl.parameters.loyalty_premium
    assert clause is not None
    clause = (
        None
        if basis is None
        else clause.model_copy(update={"service_basis": basis, "levels": levels})
    )
    params = ccnl.parameters.model_copy(update={"loyalty_premium": clause})
    seniority = (
        SeniorityFact(
            0, date(2026, 3, 1), SenioritySource.PAYSLIP, career_months=career
        )
        if not levels
        else None
    )
    ctx = replace(
        context,
        request=replace(context.request, level_code=level, seniority=seniority),
        worker_category=category,
        contract=replace(
            context.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
        payment=replace(
            context.payment, run_id=replace(context.payment.run_id, kind=kind)
        ),
    )
    found = services.career_notice(ctx)
    if expected:
        assert found is not None
        assert (found.code, found.fact, found.capability) == (
            "loyalty_career_unknown",
            "seniority",
            "bonus",
        )
        assert (found.status, found.cause, found.blocks) == (
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            False,
        )
    else:
        assert found is None


@pytest.mark.parametrize("stated", [False, True])
def test_award_keeps_the_original_settlement(
    context: RunContext,
    monkeypatch: pytest.MonkeyPatch,
    *,
    stated: bool,
) -> None:
    """Appending a career notice must not replace prior issues or the amount."""
    if stated:
        fact = SeniorityFact(
            0, date(2026, 3, 1), SenioritySource.PAYSLIP, career_months=0
        )
        context = replace(context, request=replace(context.request, seniority=fact))
    prior = CalculationIssue(
        code="prior_issue",
        capability="bonus",
        message="Prior issue",
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
    )
    settlement = LoyaltySettlement(
        amount=Decimal(25), issues=(prior,), taxed=(True, False, True)
    )
    settle = Mock(return_value=settlement)
    monkeypatch.setattr(services, "loyalty_premium", settle)
    result = services.loyalty_award(context)
    settle.assert_called_once_with(context)
    if stated:
        assert result is settlement
    else:
        assert tuple(issue.code for issue in result.issues) == (
            "prior_issue",
            "loyalty_career_unknown",
        )
        assert replace(result, issues=(prior,)) == settlement
