"""The funds and the renewal minimum of a payslip are computed once, with its context.

Commercio level 4, January 2026: the items, the projection of the
upcoming slots, the decisions and the issues of the run read one outcome
of each, with the same amounts as before.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.compensation.renewal_minimum.services import assess_run
from italian_payroll_engine.fund.health.services import contractual_funds
from italian_payroll_engine.period.context.outcome import services as outcome
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)


@pytest.mark.census("commercio-confcommercio")
def test_one_calculation_feeds_every_step(monkeypatch: pytest.MonkeyPatch) -> None:
    """One call of each per payslip, and the same payslip."""
    engine = PayrollEngine.bundled()
    before = engine.calculate_period(period(commercio_l4(), 1))
    calls = {"funds": 0, "renewal": 0}
    funds, assess = contractual_funds, assess_run

    def counted_funds(ctx: object, *, unpaid_leave: bool) -> object:
        calls["funds"] += 1
        return funds(ctx, unpaid_leave=unpaid_leave)  # type: ignore[arg-type]

    def counted_assess(ctx: object) -> object:
        calls["renewal"] += 1
        return assess(ctx)  # type: ignore[arg-type]

    monkeypatch.setattr(outcome, "contractual_funds", counted_funds)
    monkeypatch.setattr(outcome, "assess_run", counted_assess)
    after = engine.calculate_period(period(commercio_l4(), 1))

    assert calls == {"funds": 1, "renewal": 1}
    assert after.pay_items == before.pay_items
    assert after.decisions == before.decisions
    assert after.issues == before.issues
    assert after.period_net == before.period_net
