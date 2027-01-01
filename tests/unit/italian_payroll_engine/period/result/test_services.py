"""Local chaining and benefit reporting rules of a period result."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent, FringeEvent, WelfareEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
)
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.posting.services import RunCredits, RunPostings
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.result.services import (
    _benefits,
    _chainable,
    assemble_result,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunAmounts, RunEvents
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.recovery.services import CarriedRecoveries
from italian_payroll_engine.tax_credit.somma_esente.services import SommaEsenteOutcome
from italian_payroll_engine.withholding.cap.services import CappedWithholding
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ledger_entry,
    salary_item,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext


def _context(
    month: int,
    *,
    start_month: int,
    domestic: bool = False,
    region: str | None = None,
    municipality: str | None = None,
    events: tuple[WorkEvent, ...] = (),
) -> RunContext:
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            run=PayrollRun(
                RunKind.TERMINATION if month == 12 else RunKind.REGULAR, month, 2026
            ),
            ccnl_id="lavoro-domestico-convivente"
            if domestic
            else "commercio-confcommercio",
            level_code="A" if domestic else "4",
            employer=EmployerProfile(headcount=Headcount(1 if domestic else 20)),
            employment_period=EmploymentPeriod(
                date(2026, start_month, 1),
                date(2026, month, 27) if month == 12 else None,
            ),
            weekly_hours=WeeklyHours(Decimal(40)) if domestic else None,
            contributable_hours=ContributableHours(Decimal(100)) if domestic else None,
            opening_state=PeriodState.zero(),
            regione=region,
            comune_belfiore=municipality,
            events=events,
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("month", "start_month", "domestic", "region", "municipality", "chainable"),
    [
        (1, 1, False, None, None, True),
        (2, 1, False, "IT-45", "F257", False),
        (12, 12, False, None, "F257", False),
        (12, 12, False, "IT-45", None, False),
        (12, 12, False, "IT-45", "F257", True),
        (12, 12, True, None, None, True),
    ],
)
def test_only_complete_history_can_open_the_next_run(
    month: int,
    start_month: int,
    *,
    domestic: bool,
    region: str | None,
    municipality: str | None,
    chainable: bool,
) -> None:
    """Both residences are needed to chain an agent's conguaglio, not a regular run."""
    ctx = _context(
        month,
        start_month=start_month,
        domestic=domestic,
        region=region,
        municipality=municipality,
    )
    assert _chainable(ctx) is chainable


def test_benefits_value_is_not_their_taxable_base() -> None:
    """EUR 1,100 taxable fringe plus EUR 70 exempt welfare are both non-cash cost."""
    ctx = _context(
        1,
        start_month=1,
        events=(
            FringeEvent(date(2026, 1, 12), Decimal(1100)),
            WelfareEvent(date(2026, 1, 13), Decimal(70)),
        ),
    )
    events = RunEvents(*variable_events(ctx))
    benefits = _benefits(events, events.entries)
    # Art. 51 c. 3 TUIR and L. 207/2024: exceeding the EUR 1,000 threshold
    # makes the entire fringe taxable, not just the excess. Welfare stays out.
    assert benefits.value == benefits.employer_cost == 1170
    assert benefits.cash == 0
    assert benefits.inps_base == benefits.irpef_base == 1100


def test_assemble_unpaid_month_keeps_gross_but_not_cash_or_cost() -> None:
    """The salary and its full deduction stay visible but neither is paid."""
    ctx = _context(
        1,
        start_month=1,
        events=(
            AbsenceEvent(
                date(2026, 1, 1),
                Decimal(8),
                end_date=date(2026, 1, 31),
                working_days=27,
                suspends_accrual=True,
                no_pay_due=True,
            ),
        ),
    )
    events = RunEvents(*variable_events(ctx))
    # Level 4 from the 28 March 2024 agreement, p. 65. Art. 215 third
    # element is unresolved because the provincial element was not stated.
    salary = Decimal("1257.46") + Decimal("524.22")
    zero = Decimal(0)
    amounts = _PeriodAmounts(
        monthly_gross=salary,
        inps_employee=zero,
        inps_employer=zero,
        tfr=TfrAccrual(quota=zero),
        period_irpef=zero,
        period_tratt=zero,
        period_surtax=zero,
        period_taxable=zero,
        period_substitute_tax=zero,
        pdr_eligible=zero,
        projected_taxable=zero,
    )
    run = RunAmounts(
        amounts,
        ContributionBreakdown(zero, zero, ()),
        TaxComputation(
            zero,
            zero,
            zero,
            (
                TaxLineItem(
                    name="irpef_gross",
                    amount=zero,
                    rule_id="irpef_brackets",
                    fonte="art. 11 TUIR",
                ),
            ),
        ),
        None,
        None,
        None,
    )
    gross_item = salary_item("monthly_salary", salary).model_copy(
        update={"payment_date": ctx.payment.payment_date}
    )
    gross_entry = ledger_entry(
        gross_item.item_id, AccountKind.CASH_EARNINGS, salary
    ).model_copy(update={"payment_date": ctx.payment.payment_date})
    posted = RunPostings(
        amounts,
        (gross_item,),
        (gross_entry, *events.entries),
        CappedWithholding(amounts, WithholdingShortfall()),
    )
    decisions = (
        CalculationDecision(
            "base_salary",
            CalculationStatus.FINAL,
            "pay_chain_applied",
            "ccnl:base_salary",
            "2026",
            amount=salary,
        ),
        CalculationDecision(
            "absence",
            CalculationStatus.FINAL,
            "no_pay_due",
            "ccnl:absence_rules",
            "2026",
            amount=salary,
        ),
    )
    result = assemble_result(
        ctx,
        events,
        run,
        RunCredits(SommaEsenteOutcome(), CarriedRecoveries()),
        posted,
        decisions,
        "review-v1",
    )
    assert result.period_gross == result.unpaid_absence_deduction == salary
    assert result.period_net == result.period_employer_cost == 0
    assert result.bundle_version == "review-v1"
    assert tuple((d.capability, d.amount) for d in result.decisions) == (
        ("base_salary", salary),
        ("absence", salary),
    )
    assert result.pay_items == (gross_item, *events.items)
    assert result.closing_state.accrual.inps_base(2026).own == 0
    assert result.closing_state.cash.earnings.gross == salary
    assert result.closing_state.cash.payments == (ctx.payment,)
    assert [
        (line.name, line.amount, line.fonte)
        for line in result.tax_computation.components
    ] == [
        ("irpef_gross", zero, "art. 11 TUIR"),
    ]
    assert [
        (issue.fact, issue.blocks)
        for issue in result.issues
        if issue.code == "provincial_pay_element_unknown"
    ] == [
        ("provincial_pay_element", True),
    ]
