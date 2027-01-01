"""The pay in the INPS base a fund rate is read on.

Portieri A3 in March 2026: 1,359.32 a month; an hour of overtime at 15%,
1,359.32 / 195 x 1.15 = 8.0165, 8.02.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import BonusEvent, OvertimeEvent
from italian_payroll_engine.fund.health.services import contractual_funds
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.period.context.outcome import services

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.fund.health.services import FundOutcome
    from italian_payroll_engine.period.context.services import RunContext

_ID = "portieri-fabbricati-confedilizia"


def _bases(
    monkeypatch: pytest.MonkeyPatch, *events: OvertimeEvent, ccnl_id: str, level: str
) -> set[Decimal]:
    """Run April 2026 and return the bases the context was given.

    Returns:
        The distinct ``inps_pay`` the funds of the run were assessed on.
    """
    seen: set[Decimal] = set()

    def spy(ctx: RunContext, *, unpaid_leave: bool) -> FundOutcome:
        seen.add(ctx.inps_pay)
        return contractual_funds(ctx, unpaid_leave=unpaid_leave)

    monkeypatch.setattr(services, "contractual_funds", spy)
    PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                assigned_tasks={} if ccnl_id == _ID else None,
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(events=events),
        )
    )
    return seen


def test_the_base_is_the_pay_with_its_events(monkeypatch: pytest.MonkeyPatch) -> None:
    """1,359.32 alone; 1,367.34 with the overtime, not raised or rounded."""
    hours = OvertimeEvent(
        date(2026, 4, 10), Decimal(1), None, daily_hours_before=Decimal(8)
    )

    assert _bases(monkeypatch, ccnl_id=_ID, level="A3") == {Decimal("1359.32")}
    assert _bases(monkeypatch, hours, ccnl_id=_ID, level="A3") == {Decimal("1367.34")}


def test_a_ccnl_without_such_a_fund_has_no_base(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The contributions of the Commercio read their own bases."""
    bases = _bases(monkeypatch, ccnl_id="commercio-confcommercio", level="4")

    assert bases == {Decimal(0)}


def test_fund_rate_only_charges_new_pay_in_adjustment() -> None:
    """The 1.7% and 0.4% shares on €100 do not read €1,359.32 again."""
    engine = PayrollEngine.bundled()
    request = PeriodInput(
        run=PayrollRun.regular(2026, 4),
        payment_date=date(2026, 4, 27),
        employment=Employment(
            ccnl_id=_ID,
            level_code="A3",
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
            assigned_tasks={},
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
    )
    regular = engine.calculate_period(request)
    adjustment = engine.calculate_period(
        replace(
            request,
            opening_state=regular.closing_state,
            run=PayrollRun.adjustment(2026, 4),
            facts=PeriodFacts(events=(BonusEvent(date(2026, 4, 10), Decimal(100)),)),
        )
    )
    assert adjustment.period_gross == Decimal(100)
    assert [
        i.amount
        for i in regular.pay_items
        if i.item_id.startswith("assistenza_contrattuale_")
    ] == [Decimal("23.11"), Decimal("5.44")]
    assert [
        i.amount
        for i in adjustment.pay_items
        if i.item_id.startswith("assistenza_contrattuale_")
    ] == [Decimal("1.70"), Decimal("0.40")]
