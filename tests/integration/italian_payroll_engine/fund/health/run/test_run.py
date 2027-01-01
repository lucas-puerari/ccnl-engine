"""The funds and the renewal minimum of a payslip are computed once, with its context.

Commercio level 4, January 2026: the items, the projection of the
upcoming slots, the decisions and the issues of the run read one outcome
of each, with the same amounts as before.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodResult,
)
from italian_payroll_engine.compensation.renewal_minimum.services import assess_run
from italian_payroll_engine.fund.health.services import contractual_funds
from italian_payroll_engine.pay_item.models import FixedAllowanceEarning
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


def _est(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.rsplit("_", 1)[-1]: item.amount
        for item in result.pay_items
        if item.item_id.startswith("fondo_est_")
    }


def test_fondo_est_shares_are_not_repeated_in_an_adjustment() -> None:
    """Regular: €13 employer, 10% x €13 = €1.30 solidarity, €2 worker.

    All three fixed amounts used to repeat on the empty adjustment. The next
    regular month still owes them; a thirteenth owes none.
    """
    engine = PayrollEngine.bundled()
    january = period(commercio_l4(), 1)
    regular = engine.calculate_period(january)
    shares = {"er": Decimal(13), "solidarity": Decimal("1.30"), "emp": Decimal(2)}
    assert _est(regular) == shares
    (decision,) = (d for d in regular.decisions if d.inputs.get("fund") == "fondo_est")
    assert (decision.reason_code, decision.amount) == ("fund_paid", Decimal("16.30"))
    opened = replace(january, opening_state=regular.closing_state)
    adjustment = replace(opened, run=PayrollRun.adjustment(2026, 1))
    adjusted = engine.calculate_period(adjustment)
    assert _est(adjusted) == {}
    with pytest.raises(InvalidInputError, match="already closed"):
        engine.calculate_period(opened)
    february = period(january.employment, 2)
    assert (
        _est(
            engine.calculate_period(
                replace(february, opening_state=adjusted.closing_state)
            )
        )
        == shares
    )
    extra = replace(
        opened, run=PayrollRun.thirteenth(2026, 1), payment_date=date(2026, 1, 29)
    )
    assert _est(engine.calculate_period(extra)) == {}


def test_fondo_est_alternative_is_paid_once() -> None:
    """An employer paying EBT but not Fondo Est owes €16 in the regular run."""
    engine = PayrollEngine.bundled()
    january = period(commercio_l4(), 1)
    january = replace(
        january,
        employer=replace(january.employer, contractual_funds=frozenset({"ebt"})),
    )
    regular = engine.calculate_period(january)
    adjusted = engine.calculate_period(
        replace(
            january,
            opening_state=regular.closing_state,
            run=PayrollRun.adjustment(2026, 1),
        )
    )

    def elements(result: PeriodResult) -> list[Decimal]:
        """Collect the items that replace Fondo Est contributions.

        Returns:
            The amounts of the alternative element on the payslip.
        """
        return [
            i.amount
            for i in result.pay_items
            if isinstance(i, FixedAllowanceEarning)
            and i.allowance_code == "fondo_est_element"
        ]

    assert elements(regular) == [Decimal(16)]
    assert elements(adjusted) == []
