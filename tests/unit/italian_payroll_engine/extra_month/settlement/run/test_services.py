"""Run settlements use the applicable pay terms and policy axes."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.extra_month.settlement.run.services import (
    run_settlement,
    with_advance_adjustment,
)
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyResolver, _Rule
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _closing_context(*, contribution: str, tax: str, tfr: str) -> RunContext:
    """Build a closing context with a recovery under the supplied policy.

    Returns:
        Context recovering one twelfth of a 1,200 advance.
    """
    window = ExtraMonthWindow(
        ExtraMonthKind.FOURTEENTH,
        2026,
        date(2026, 11, 30),
        Decimal(10),
        weighted=Decimal(10),
        days_known=False,
        advance=(Decimal(12), Decimal(1200), Decimal(1080)),
    )
    state = PeriodState.zero()
    opening = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    ctx = run_context(
        "funivie-anef",
        "4",
        month=12,
        run=PayrollRun.regular(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        opening_state=opening,
    )
    rule = _Rule(
        policy_id="test/advance",
        policy_version="1",
        kinds=("extra_month_earning",),
        effective_from=date(2020, 1, 1),
        effective_until=None,
        tax=tax,
        contribution=contribution,
        tfr=tfr,
        cost="employee_cash",
        legal_basis="test",
    )
    return replace(ctx, resolver=PolicyResolver([rule]))


@pytest.mark.parametrize(
    ("contribution", "tax", "tfr", "inps_base", "irpef_base", "tfr_base"),
    [
        pytest.param(
            "excluded", "ordinary", "included", 117, 23, 41, id="outside-inps"
        ),
        pytest.param("included", "exempt", "included", 17, 123, 41, id="outside-irpef"),
        pytest.param("included", "ordinary", "excluded", 17, 23, 131, id="outside-tfr"),
    ],
)
def test_recovery_reduces_only_the_bases_that_include_it(
    contribution: str,
    tax: str,
    tfr: str,
    inps_base: int,
    irpef_base: int,
    tfr_base: int,
) -> None:
    """Recover 1200/12 in gross and 1080/12 in TFR where each axis applies."""
    ctx = _closing_context(contribution=contribution, tax=tax, tfr=tfr)
    initial = ExtraMonthSettlement(
        inps_base=Decimal(117), irpef_base=Decimal(123), tfr_base=Decimal(131)
    )
    settled = with_advance_adjustment(initial, ctx)
    assert (settled.inps_base, settled.irpef_base, settled.tfr_base) == (
        Decimal(inps_base),
        Decimal(irpef_base),
        Decimal(tfr_base),
    )


def test_reconciliation_posts_one_signed_adjustment_item() -> None:
    """One reconciliation item recovers 1200/12, not another instalment."""
    ctx = _closing_context(contribution="included", tax="ordinary", tfr="included")
    settled = with_advance_adjustment(ExtraMonthSettlement(), ctx)
    (item,) = settled.items
    assert item.source == "extra-month advance reconciliation"
    assert item.quantity == Decimal(1)
    assert item.amount == Decimal(-100)


def test_reconciliation_entry_records_resolved_policy() -> None:
    """The ledger retains the identifier of the policy applied to the recovery."""
    ctx = _closing_context(contribution="included", tax="ordinary", tfr="included")
    settled = with_advance_adjustment(ExtraMonthSettlement(), ctx)
    assert settled.entries[0].policy_decision_id == "test/advance"


@pytest.mark.parametrize(
    ("window_pay", "expected"),
    [
        pytest.param(None, "896.57", id="run-pay"),
        pytest.param(1200, "600.00", id="supplied-window-pay"),
    ],
)
def test_fourteenth_settlement_uses_selected_pay_less_prior_credit(
    window_pay: int | None, expected: str
) -> None:
    """July through March earns 9/12 of pay, less 9/12 of the art. 143 credit.

    Level 4 art. 140 pay is 1595.42: 9/12 rounds to 1196.57; the credit
    is 300. Valuing the same window at 1200 gives 900 before the credit.
    """
    hired, ended = date(2024, 2, 16), date(2026, 3, 31)
    start = date(2025, 7, 1)
    accrual = ExtraMonthAccrual(
        kind=ExtraMonthKind.FOURTEENTH,
        window=AccrualWindow(start, start, date(2026, 6, 30)),
        months=9,
        ended_on=ended,
    )
    ctx = run_context(
        "studi-professionali-confprofessioni",
        "4",
        month=3,
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 4, 7),
        employment_period=EmploymentPeriod(hired, ended),
        seniority=None,
        prior_extra_month_amount=Decimal(400),
        extra_month_settlements=(accrual,),
    )
    chains = (
        ()
        if window_pay is None
        else (MonthlyPayChain(Decimal(window_pay), Decimal(0), ()),)
    )
    settled = run_settlement(ctx, chains)

    (item,) = settled.items
    (entry,) = settled.entries
    assert item.amount == entry.amount == Decimal(expected)
    assert item.competence_period == CompetencePeriod(year=2026, month=3)
    assert item.payment_date == date(2026, 4, 7)
    assert item.item_id == "extra_month_fourteenth_2026-03-regular"
    assert entry.policy_decision_id == "it/earning/extra_month"
