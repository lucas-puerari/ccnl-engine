"""The survivor payment is triggered by death in the closing wage month."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.closing.rules import settled
from italian_payroll_engine.balance.serializers import (
    period_state_from_json,
    period_state_to_json,
)
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.events import AbsenceEvent, TerminationTFREvent
from italian_payroll_engine.inputs import Weekday, WeeklyHours
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.step.input.death.services import (
    run_death_month_balance as death_month_balance,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.termination.notice.settlement.services import notice_tax
from tests.unit.italian_payroll_engine.working_time.category.builders import context

_CCNL = "sanita-privata-aiop-aris"


@pytest.mark.parametrize(
    ("day", "week", "accrued", "amount"),
    [
        (16, None, "753.22", "753.22"),
        (27, None, "1332.62", "173.82"),
        (27, 5, "1332.62", "173.82"),
        (30, 6, "1448.50", "57.94"),
    ],
)
def test_balance_starts_the_day_after_death(
    day: int, week: int | None, accrued: str, amount: str
) -> None:
    """The €1506.44 wage less the accrued ordinary pay prices the rest."""
    ctx = context(_CCNL, "A1")
    period = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, day), TerminationCause.DEATH
    )
    request = replace(ctx.request, employment_period=period, full_time_week_days=week)
    ctx = build_context(request, ctx.repo, ctx.resolver)
    settlement = death_month_balance(ctx)
    (item,), (entry,), (decision,) = (
        settlement.items,
        settlement.entries,
        settlement.decisions,
    )
    assert item.amount == entry.amount == decision.amount == Decimal(amount)
    assert item.kind == "death_month_balance_item"
    assert item.quantity == Decimal(1)
    assert entry.account is AccountKind.CASH_EARNINGS
    assert decision.inputs == {
        "accrued_wage": Decimal(accrued),
        "month_end_wage": Decimal("1506.44"),
    }
    assert decision.source is not None
    assert decision.source.section == "Art. 75"
    tax = notice_tax(ctx, (item,), Decimal(0), Decimal("0.20"))
    assert tax.entries[0].account is AccountKind.SEPARATE_TAX
    assert tax.entries[0].amount == (Decimal(amount) / 5).quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    ("ended", "cause", "kind"),
    [
        (None, None, RunKind.REGULAR),
        (date(2026, 3, 27), TerminationCause.RESIGNATION, RunKind.REGULAR),
        (date(2026, 3, 31), TerminationCause.DEATH, RunKind.REGULAR),
        (date(2026, 2, 27), TerminationCause.DEATH, RunKind.TERMINATION),
        (date(2026, 3, 27), TerminationCause.DEATH, RunKind.THIRTEENTH),
    ],
)
def test_no_balance_without_a_payable_time_in_the_closing_month(
    ended: date | None,
    cause: TerminationCause | None,
    kind: RunKind,
) -> None:
    """Do not pay outside the closing month or without days to pay."""
    ctx = context(_CCNL, "A1")
    period = None if ended is None else EmploymentPeriod(date(2020, 1, 1), ended, cause)
    assert ctx.request.run is not None
    run = replace(ctx.request.run, run_kind=kind)
    ctx = replace(
        ctx,
        request=replace(ctx.request, run=run, employment_period=period),
        payment=replace(ctx.payment, run_id=run.identifier),
    )
    assert not death_month_balance(ctx).items


def test_later_termination_pays_only_when_the_regular_run_did_not() -> None:
    """Closing regular wages does not close an independent survivor balance."""
    ctx = context(_CCNL, "A1")
    period = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, 27), TerminationCause.DEATH
    )
    ctx = build_context(
        replace(ctx.request, employment_period=period), ctx.repo, ctx.resolver
    )
    regular = death_month_balance(ctx)
    missing = notice_tax(ctx, regular.items, Decimal(0), None)
    assert missing.entries == ()
    (issue,) = missing.issues
    assert issue.message.startswith(
        "the survivor payment is taxed at the rate of the TFR"
    )
    original_id = ctx.payment.run_id
    recorded = settled(ctx.opening.termination, original_id, regular.entries)
    assert recorded.death_month_balance_paid_by == original_id
    assert recorded.notice_paid_by is None
    assert recorded.tfr_settled_by is None
    assert ctx.request.run is not None
    run = replace(ctx.request.run, run_kind=RunKind.TERMINATION)
    termination = replace(
        ctx,
        request=replace(ctx.request, run=run),
        payment=replace(ctx.payment, run_id=run.identifier),
        proration=replace(ctx.proration, posted_by=str(original_id)),
    )
    assert [i.amount for i in death_month_balance(termination).items] == [
        Decimal("173.82")
    ]
    opening = replace(termination.opening, termination=recorded)
    opening = period_state_from_json(period_state_to_json(opening, envelope={})).state
    termination = replace(
        termination, request=replace(termination.request, opening_state=opening)
    )
    assert not death_month_balance(termination).items


def test_a_stated_schedule_can_leave_no_work_after_death() -> None:
    """With Tuesday rest and four scheduled days, March 28 is the last workday."""
    ctx = context(_CCNL, "A1")
    period = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, 28), TerminationCause.DEATH
    )
    request = replace(
        ctx.request,
        employment_period=period,
        full_time_week_days=4,
        weekly_rest_day=Weekday.TUESDAY,
    )
    assert not death_month_balance(build_context(request, ctx.repo, ctx.resolver)).items


@pytest.mark.parametrize("month", range(1, 13))
@pytest.mark.parametrize("where", ["first", "middle", "penultimate", "last"])
@pytest.mark.parametrize("week", [None, 5, 6])
@pytest.mark.parametrize(("level", "ordinary_hours"), [("A", 36), ("E2", 38)])
@pytest.mark.parametrize("part_time", [False, True])
def test_balance_completes_every_ordinary_month(
    month: int,
    where: str,
    week: int | None,
    level: str,
    ordinary_hours: int,
    part_time: bool,
) -> None:
    """Add the balance to the engine's accrued wages, not to another proration."""
    last = monthrange(2026, month)[1]
    day = {"first": 1, "middle": 15, "penultimate": last - 1, "last": last}[where]
    ctx = context(_CCNL, level)
    run = PayrollRun.regular(2026, month)
    hired = date(2020, 1, 1)
    request = replace(
        ctx.request,
        period_id=replace(ctx.request.period_id, month=month),
        run=run,
        payment_date=date(2026, month, last),
        full_time_week_days=week,
        weekly_hours=WeeklyHours(Decimal(ordinary_hours) / (2 if part_time else 1)),
        employment_period=EmploymentPeriod(hired),
    )
    ordinary = build_context(request, ctx.repo, ctx.resolver)
    ended = replace(
        request,
        employment_period=EmploymentPeriod(
            hired,
            date(2026, month, day),
            TerminationCause.DEATH,
        ),
    )
    accrued = build_context(ended, ctx.repo, ctx.resolver)
    items = death_month_balance(accrued).items
    expected = ordinary.monthly_gross - accrued.monthly_gross
    assert [i.amount for i in items] == ([expected] if expected else [])


def test_termination_reprices_ordinary_pay_without_settlement_events() -> None:
    """The hire-date proration and actual unpaid day stay in both wage quotes."""
    end = date(2026, 3, 16)
    unpaid = AbsenceEvent(date(2026, 3, 11), Decimal(6), working_days=1)
    tfr = TerminationTFREvent(
        end, amount=Decimal(1000), separate_tax_rate=Decimal("0.20")
    )
    ctx = context(_CCNL, "A")
    request = replace(
        ctx.request,
        events=(unpaid, tfr),
        run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
        employment_period=EmploymentPeriod(
            date(2026, 3, 10), end, TerminationCause.DEATH
        ),
    )
    settlement = death_month_balance(build_context(request, ctx.repo, ctx.resolver))
    (decision,) = settlement.decisions
    assert decision.inputs == {
        "accrued_wage": Decimal("282.20"),
        "month_end_wage": Decimal("1015.93"),
    }
    assert decision.amount == Decimal("733.73")


def test_a_contract_without_the_clause_has_no_survivor_balance() -> None:
    """A different agreement continues to pay no such automatic item."""
    ctx = context("commercio-confcommercio", "4")
    period = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, 27), TerminationCause.DEATH
    )
    assert not death_month_balance(
        replace(ctx, request=replace(ctx.request, employment_period=period))
    ).items
