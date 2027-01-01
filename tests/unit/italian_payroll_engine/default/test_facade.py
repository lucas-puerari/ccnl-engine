"""The fact facade inspects the run made with the engine's own configuration."""

from __future__ import annotations

from decimal import ROUND_DOWN, getcontext, localcontext
from typing import TYPE_CHECKING
from unittest.mock import Mock, call, sentinel

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.default import facade
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    import pytest


def test_required_facts_inspects_the_configured_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Convert, compute and inspect in engine decimals; return the facts unchanged."""
    request = period(commercio_l4(), 1)
    repo, resolver = bundled_repository(), bundled_policies()
    engine = PayrollEngine(
        repository=repo, policies=resolver, mode=EngineMode.OPERATIONAL
    )
    facts = (sentinel.withholding_fact, sentinel.contract_fact)
    steps = Mock()
    contexts: list[tuple[int, str]] = []

    def in_engine_context(result: object) -> object:
        contexts.append((getcontext().prec, getcontext().rounding))
        return result

    steps.convert.side_effect = lambda *_a, **_kw: in_engine_context(
        sentinel.run_request
    )
    steps.calculate.side_effect = lambda *_a, **_kw: in_engine_context(
        sentinel.period_result
    )
    steps.inspect.side_effect = lambda *_a, **_kw: in_engine_context(facts)
    monkeypatch.setattr(facade, "period_request", steps.convert)
    monkeypatch.setattr(facade, "calculate_period", steps.calculate)
    monkeypatch.setattr(facade, "required_facts", steps.inspect)

    with localcontext(prec=5, rounding=ROUND_DOWN):
        result = facade.FactFacade.required_facts(engine, request)
        assert (getcontext().prec, getcontext().rounding) == (5, ROUND_DOWN)

    assert contexts == [(ENGINE_CONTEXT.prec, ENGINE_CONTEXT.rounding)] * 3
    assert steps.mock_calls == [
        call.convert(request),
        call.calculate(
            sentinel.run_request,
            repo=repo,
            resolver=resolver,
            bundle_version=repo.bundle_version,
            mode=EngineMode.OPERATIONAL,
        ),
        call.inspect(request, sentinel.period_result),
    ]
    assert result is facts
