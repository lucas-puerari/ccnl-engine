"""The survivor payment is triggered by death in the closing wage month."""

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
from italian_payroll_engine.inputs import Weekday
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.termination.death.month.services import death_month_balance
from italian_payroll_engine.termination.notice.settlement.services import notice_tax
from tests.unit.italian_payroll_engine.working_time.category.builders import context

_CCNL = "sanita-privata-aiop-aris"


@pytest.mark.parametrize(
    ("day", "week", "units", "divisor", "amount"),
    [
        (16, None, 13, 26, "753.22"),
        (27, None, 3, 26, "173.82"),
        (27, 5, 2, 22, "136.95"),
        (30, None, 1, 26, "57.94"),
    ],
)
def test_balance_starts_the_day_after_death(
    day: int, week: int | None, units: int, divisor: int, amount: str
) -> None:
    """The €1506.44 wage is unchanged; 26ths or the stated schedule price the rest."""
    ctx = context(_CCNL, "A1")
    period = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, day), TerminationCause.DEATH
    )
    ctx = replace(
        ctx,
        request=replace(
            ctx.request, employment_period=period, full_time_week_days=week
        ),
    )
    settlement = death_month_balance(ctx)
    (item,), (entry,), (decision,) = (
        settlement.items,
        settlement.entries,
        settlement.decisions,
    )
    assert item.amount == entry.amount == decision.amount == Decimal(amount)
    assert item.kind == "death_month_balance_item"
    assert entry.account is AccountKind.CASH_EARNINGS
    assert decision.inputs == {
        "divisor": Decimal(divisor),
        "units": Decimal(units),
        "monthly_wage": Decimal("1506.44"),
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
    ctx = replace(ctx, request=replace(ctx.request, employment_period=period))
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
    assert not death_month_balance(replace(ctx, request=request)).items


def test_a_contract_without_the_clause_has_no_survivor_balance() -> None:
    """A different agreement continues to pay no such automatic item."""
    ctx = context("commercio-confcommercio", "4")
    period = EmploymentPeriod(
        date(2020, 1, 1), date(2026, 3, 27), TerminationCause.DEATH
    )
    assert not death_month_balance(
        replace(ctx, request=replace(ctx.request, employment_period=period))
    ).items
