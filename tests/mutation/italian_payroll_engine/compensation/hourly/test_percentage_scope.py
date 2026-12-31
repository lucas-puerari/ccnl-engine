"""Context of errors in projected hourly percentage pay."""

from __future__ import annotations

from datetime import date
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import SeriesGapError
from italian_payroll_engine.compensation.hourly import services
from italian_payroll_engine.compensation.hourly.services import (
    percentage_rules,
    upcoming_percentages,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.errors import MissingRuleError
from tests.mutation.italian_payroll_engine.compensation.hourly import (
    test_percentage_contract,
)


def test_upcoming_percentages_scopes_projection_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A dated component gap in the projection identifies the contract and feature."""
    ctx = test_percentage_contract._context()
    day = ctx.contract.tctx.competence
    resumes = date(2026, 2, 1)
    gap = Mock(side_effect=SeriesGapError(day, None, resumes))
    monkeypatch.setattr(services, "percentage_base", gap)
    with pytest.raises(MissingRuleError) as raised:
        upcoming_percentages(
            ctx.contract.ccnl, ctx.chain, day, (), Permanent(), frozenset()
        )
    error = raised.value
    assert (error.as_of, error.feature, error.ruleset) == (
        day,
        "base_salary",
        "edilizia-ance",
    )
    assert error.remediation is not None
    assert "2026-02-01" in error.remediation


def test_percentage_rules_passes_the_competence_year(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Both clauses share the rule identity for the same competence year."""
    ctx = test_percentage_contract._context(day=date(2027, 1, 1))
    rule = Mock(wraps=_ccnl_rule)
    monkeypatch.setattr(services, "_ccnl_rule", rule)
    assert [name for name, _ in percentage_rules(ctx)] == [
        "ccnl/edilizia-ance:hourly_pay.percentages[RIPOSI_ANNUI]",
        "ccnl/edilizia-ance:hourly_pay.percentages[CASSA_EDILE]",
    ]
    rule.assert_called_once_with(ctx.contract.ccnl, 2027)
