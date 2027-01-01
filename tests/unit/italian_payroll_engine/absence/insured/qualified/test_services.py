"""Direct checks of the qualified worker's contribution rate and pay chain."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock, sentinel

import pytest

from italian_payroll_engine.absence.insured.qualified import services
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.integration.italian_payroll_engine.absence.insured.recall import (
    test_handlers as recall,
)
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req


@pytest.mark.parametrize(
    ("with_pay", "with_chain", "fund", "expected"),
    [
        (False, True, False, None),
        (True, False, False, None),
        (True, True, False, "0.09"),
        (True, True, True, "0.0925"),
    ],
)
def test_qualified_pay_uses_permanent_employee_rates(
    monkeypatch: pytest.MonkeyPatch,
    *,
    with_pay: bool,
    with_chain: bool,
    fund: bool,
    expected: str | None,
) -> None:
    """The qualified chain gets 9%, or 9.25% with the worker's fund share."""
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    chain = MonthlyPayChain(Decimal(2500), Decimal(10), ())
    ctx = replace(ctx, qualified_chain=chain if with_chain else None)
    rates = Mock(return_value=SimpleNamespace(employee_rate=Decimal(".09")))
    covered = Mock(return_value=sentinel.fund if fund else None)
    owed = Mock(return_value=(Decimal(".0025"), Decimal(".0075")) if fund else None)
    monkeypatch.setattr(services, "resolve_rates", rates)
    monkeypatch.setattr(services, "covered_fund", covered)
    monkeypatch.setattr(services, "owed_rates", owed)
    actual = services.qualified_pay(ctx, recall._PAY if with_pay else None)
    if expected is None:
        assert actual is None
        rates.assert_not_called()
        covered.assert_not_called()
        owed.assert_not_called()
    else:
        assert actual == replace(
            recall._PAY, chain=chain, employee_rate=Decimal(expected)
        )
        rates.assert_called_once_with(
            ctx.contract.year_rules, Permanent(), ctx.worker_category
        )
        covered.assert_called_once_with(ctx)
        owed.assert_called_once_with(
            covered.return_value, Permanent(), ctx.worker_category
        )
