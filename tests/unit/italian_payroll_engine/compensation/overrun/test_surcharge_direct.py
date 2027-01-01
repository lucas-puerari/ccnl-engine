"""Direct checks of overrun days, pay and conversion notices."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.overrun.results import OverrunSurcharge
from italian_payroll_engine.compensation.overrun.services import overrun_surcharge
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2025, 5, 1)
_TERM = date(2026, 4, 30)


def _context(month: int) -> RunContext:
    """Use a controlled regular monthly amount of 1500.15.

    Returns:
        The run context for direct surcharge tests.
    """
    ctx = build_context(_req(month), bundled_repository(), bundled_policies())
    return replace(
        ctx, regular_chain=MonthlyPayChain(Decimal("1500.15"), Decimal(0), ())
    )


@pytest.mark.parametrize(
    "guard", ["permanent", "term", "period", "category", "extra", "within", "short"]
)
def test_no_surcharge_when_the_run_is_out_of_scope(guard: str) -> None:
    """Only a paid month with a known term and actual eligible overrun qualifies."""
    ctx = _context(4 if guard == "within" else 5)
    terms = FixedTerm(term_ends_on=None if guard == "term" else _TERM)
    period = EmploymentPeriod(_HIRED)
    if guard == "short":
        terms = FixedTerm(
            term_ends_on=date(2026, 5, 1), naspi_exclusion=NaspiExclusion.SHORT_SERVICE
        )
        period = EmploymentPeriod(date(2026, 5, 1), date(2026, 5, 3))
    request = replace(
        ctx.request,
        employment_period=None if guard == "period" else period,
        contract_type=ctx.request.contract_type if guard == "permanent" else terms,
    )
    ctx = replace(
        ctx,
        request=request,
        worker_category=WorkerCategory.DIRIGENTE
        if guard == "category"
        else ctx.worker_category,
    )
    if guard == "extra":
        payment = replace(
            ctx.payment, run_id=replace(ctx.payment.run_id, kind=RunKind.THIRTEENTH)
        )
        ctx = replace(ctx, payment=payment)
    assert overrun_surcharge(ctx) == OverrunSurcharge()


@pytest.mark.parametrize(
    ("month", "day", "all_unpaid", "quantity", "days_of_pay", "amount", "code"),
    [
        (5, 11, False, 10, "2.2", "110.01", "fixed_term_past_its_term"),
        (5, 1, True, 0, "0", "0", "fixed_term_past_its_term"),
        (6, 20, False, 19, "7.6", "380.04", "fixed_term_converted"),
    ],
)
def test_the_notice_and_posting_use_the_actual_days(
    month: int,
    day: int,
    *,
    all_unpaid: bool,
    quantity: int,
    days_of_pay: str,
    amount: str,
    code: str,
) -> None:
    """May omits the unpaid tenth day but keeps the ninth with pay due."""
    ctx = _context(month)
    events: tuple[AbsenceEvent, ...] = ()
    if month == 5:
        events = (
            AbsenceEvent(
                date(2026, 5, 1 if all_unpaid else 10), Decimal(8), no_pay_due=True
            ),
        )
        if not all_unpaid:
            events += (AbsenceEvent(date(2026, 5, 9), Decimal(2)),)
    ctx = replace(
        ctx,
        request=replace(
            ctx.request,
            employment_period=EmploymentPeriod(_HIRED, date(2026, month, day)),
            contract_type=FixedTerm(term_ends_on=_TERM),
            events=events,
        ),
    )
    result = overrun_surcharge(ctx)
    (issue,) = result.issues
    assert (issue.code, issue.capability, issue.fact) == (code, "base_salary", None)
    assert (issue.cause, issue.status, issue.blocks) == (
        IssueCause.CONDITION,
        CalculationStatus.PROVISIONAL,
        False,
    )
    assert result.amount == Decimal(amount)
    if not quantity:
        assert (result.items, result.entries, result.decisions) == ((), (), ())
        return
    (item,) = result.items
    (decision,) = result.decisions
    assert (item.quantity, item.amount) == (Decimal(quantity), Decimal(amount))
    assert result.taxed == (True, True, True)
    assert (decision.rule, decision.rule_version, decision.reason_code) == (
        "law/fixed-term-overrun:dlgs81-2015-art22",
        "2026",
        "fixed_term_overrun",
    )
    assert decision.amount == Decimal(amount)
    assert dict(decision.inputs) == {
        "term_ends_on": "2026-04-30",
        "days": Decimal(quantity),
        "days_of_pay": Decimal(days_of_pay),
        "monthly": Decimal("1500.15"),
    }
