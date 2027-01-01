"""Arrears posting after the contributions of the run have been allocated."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import ArrearsEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.arrears.services import run_arrears
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunEvents, run_amounts
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CENT = Decimal("0.01")
_GROSS = Decimal(1000)


def _context(event: ArrearsEvent, *, domestic: bool = False) -> RunContext:
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=date(2026, 1, 27),
            ccnl_id="lavoro-domestico-convivente"
            if domestic
            else "metalmeccanico-federmeccanica",
            level_code="A" if domestic else "C3",
            employer=EmployerProfile(headcount=Headcount(1 if domestic else 50)),
            opening_state=PeriodState.zero(),
            events=(event,),
            category=None if domestic else WorkerCategory.IMPIEGATO,
            weekly_hours=WeeklyHours(Decimal(40)) if domestic else None,
            contributable_hours=ContributableHours(Decimal(100)) if domestic else None,
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("caller", "settled", "rate_source"),
    [
        (None, None, None),
        (None, Decimal("0.25"), "tfr_settlement"),
        (Decimal("0.23"), Decimal("0.25"), "caller"),
    ],
)
def test_termination_award_uses_settlement_rate_only_if_unstated(
    caller: Decimal | None, settled: Decimal | None, rate_source: str | None
) -> None:
    """Art. 19 c. 2 TUIR: use the award net of its share of employee INPS."""
    ctx = _context(
        ArrearsEvent(
            date(2026, 1, 10), _GROSS, separate_tax_rate=caller, on_termination=True
        )
    )
    original = RunEvents(*variable_events(ctx))
    events, remaining = run_arrears(
        ctx, original, run_amounts(ctx, original.totals), settled
    )
    # C3 June 2025 wage EUR 2,158.26; INPS base rounds to 3,158, then
    # worker IVS 9.19% and CIGS 0.30% are rounded separately.
    base = Decimal(3158)
    contributions = sum(
        (base * Decimal(rate)).quantize(_CENT, ROUND_HALF_UP)
        for rate in ("0.0919", "0.003")
    )
    share = (contributions * _GROSS / base).quantize(_CENT, ROUND_HALF_UP)
    taxable = _GROSS - share
    (decision,) = [
        d for d in events.totals.decisions if d.reason_code == "termination_award"
    ]
    assert decision.inputs["employee_inps"] == share
    assert decision.inputs["taxable"] == taxable
    assert remaining.amounts.apart_inps == 0
    issues = [
        i.blocks
        for i in events.totals.issues
        if i.code == "termination_award_rate_unknown"
    ]
    withholding = [
        e.amount for e in events.entries if e.account is AccountKind.SEPARATE_TAX
    ]
    rate = caller if caller is not None else settled
    if rate is None:
        assert decision.amount is None
        assert not withholding
        assert issues == [True]
    else:
        expected = (taxable * rate).quantize(_CENT, ROUND_HALF_UP)
        assert decision.amount == expected
        assert decision.inputs["rate_source"] == rate_source
        assert withholding == [expected]
        assert not issues


def test_household_does_not_tax_arrears_or_request_a_tax_rate() -> None:
    """Art. 23 c. 1 DPR 600/1973: the household is not a withholding agent."""
    ctx = _context(
        ArrearsEvent(date(2026, 1, 10), _GROSS, reference_period=PeriodId(2025, 1)),
        domestic=True,
    )
    original = RunEvents(*variable_events(ctx))
    events, _ = run_arrears(ctx, original, run_amounts(ctx, original.totals), None)
    (decision,) = [
        d for d in events.totals.decisions if d.capability == "contract_renewal_arrears"
    ]
    assert decision.reason_code == "not_withholding_agent"
    assert decision.amount == 0
    assert not [
        entry for entry in events.entries if entry.account is AccountKind.SEPARATE_TAX
    ]
    assert not [
        (i.code, i.blocks)
        for i in events.totals.issues
        if i.capability == "contract_renewal_arrears"
    ]
