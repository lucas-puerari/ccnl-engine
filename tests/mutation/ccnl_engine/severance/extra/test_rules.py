"""The TFR of a run beside the share of its pay: the three quotas add up."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from ccnl_engine.severance.extra import rules

if TYPE_CHECKING:
    import pytest

    from ccnl_engine.period.context.services import RunContext


def test_the_quotas_add_up(monkeypatch: pytest.MonkeyPatch) -> None:
    """The overtime reads the contract, the events and the day of the run."""
    day = date(2026, 3, 31)
    contract = SimpleNamespace(
        ccnl="ccnl", level="4", tctx=SimpleNamespace(competence=day)
    )
    run = cast(
        "RunContext",
        SimpleNamespace(contract=contract, request=SimpleNamespace(events=("e",))),
    )
    seen: list[object] = []

    def overtime(*read: object) -> Decimal:
        seen.extend(read)
        return Decimal(1)

    def quota(amount: int) -> object:
        return lambda ctx: Decimal(amount) if ctx is run else None

    monkeypatch.setattr(rules, "overtime_tfr", overtime)
    monkeypatch.setattr(rules, "supplementary_tfr", quota(10))
    monkeypatch.setattr(rules, "home_work_tfr", quota(100))

    assert rules.extra_tfr_quota(run) == Decimal(111)
    assert seen == ["ccnl", "4", ("e",), day]
