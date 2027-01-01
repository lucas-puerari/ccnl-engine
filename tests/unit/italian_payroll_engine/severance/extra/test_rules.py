"""The TFR of a run beside the share of its pay: the four quotas add up."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.severance.extra import rules

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.period.context.services import RunContext


def test_the_quotas_add_up(monkeypatch: pytest.MonkeyPatch) -> None:
    """The overtime reads the contract, the events and the day of the run."""
    day = date(2026, 3, 31)
    contract = SimpleNamespace(
        ccnl="ccnl", level="4", tctx=SimpleNamespace(competence=day)
    )
    run = cast(
        "RunContext",
        SimpleNamespace(
            contract=contract,
            request=SimpleNamespace(events=("e",), solidarity_lost_tfr_pay=None),
        ),
    )
    seen: list[object] = []

    def overtime(*read: object) -> Decimal:
        seen.extend(read)
        return Decimal(1)

    def quota(amount: int) -> object:
        return lambda ctx: Decimal(amount) if ctx is run else None

    def nights(*read: object) -> Decimal:
        assert read == ("ccnl", "4", ("e",), day)
        return Decimal(1000)

    monkeypatch.setattr(rules, "overtime_tfr", overtime)
    monkeypatch.setattr(rules, "non_ordinary_tfr", nights)
    monkeypatch.setattr(rules, "supplementary_tfr", quota(10))
    monkeypatch.setattr(rules, "home_work_tfr", quota(100))

    assert rules.extra_tfr_quota(run) == Decimal(1111)
    assert seen == ["ccnl", "4", ("e",), day]


def test_solidarity_lost_pay_counts_for_another_agreement(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The statutory TFR quota is independent of the collective agreement."""
    contract = SimpleNamespace(
        ccnl=SimpleNamespace(meta=SimpleNamespace(ccnl_id="another-agreement")),
        level="4",
        tctx=SimpleNamespace(competence=date(2026, 3, 1)),
        year_rules=SimpleNamespace(
            tfr=SimpleNamespace(accrual_divisor=Decimal("13.5"))
        ),
    )
    run = cast(
        "RunContext",
        SimpleNamespace(
            contract=contract,
            request=SimpleNamespace(events=(), solidarity_lost_tfr_pay=Decimal(1350)),
        ),
    )
    monkeypatch.setattr(rules, "overtime_tfr", lambda *args: Decimal(0))
    monkeypatch.setattr(rules, "non_ordinary_tfr", lambda *args: Decimal(0))
    monkeypatch.setattr(rules, "supplementary_tfr", lambda ctx: Decimal(0))
    monkeypatch.setattr(rules, "home_work_tfr", lambda ctx: Decimal(0))
    assert rules.extra_tfr_quota(run) == Decimal(100)
