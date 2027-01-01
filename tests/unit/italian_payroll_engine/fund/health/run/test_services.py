"""The funds of a run are computed once and reused by every step of the run."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

from italian_payroll_engine.fund.health.run import services

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.period.context.services import RunContext


def test_a_context_without_funds_computes_them_now(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Context built without its funds: the outcome of contractual_funds, once."""
    ctx = SimpleNamespace(funds=None)
    computed = object()
    contractual = Mock(return_value=computed)
    monkeypatch.setattr(services, "contractual_funds", contractual)
    assert services.run_funds(cast("RunContext", ctx)) is computed
    contractual.assert_called_once_with(ctx)


def test_a_context_with_funds_keeps_them(monkeypatch: pytest.MonkeyPatch) -> None:
    """Context already holding its funds: returned as they are, none recomputed."""
    held = object()
    ctx = SimpleNamespace(funds=held)
    contractual = Mock(side_effect=AssertionError("computed twice"))
    monkeypatch.setattr(services, "contractual_funds", contractual)
    assert services.run_funds(cast("RunContext", ctx)) is held
    contractual.assert_not_called()
