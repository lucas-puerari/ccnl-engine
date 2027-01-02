"""What a line of an insured leave takes off the TFR base beside its amount."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.absence.insured.posting.services import (
    _never_in_tfr,
    post_lines,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.inputs import FixedTerm, WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
    MaternityItem,
    WorkInjuryItem,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import context


@pytest.mark.parametrize(
    ("amount", "part"),
    [("-100.00", "-2.00"), ("0.01", "0"), ("100.00", "0")],
)
def test_only_a_deduction_holds_what_the_tfr_never_had(amount: str, part: str) -> None:
    """2% of the pay is out of the TFR base: a line that pays leaves it there."""
    ctx = SimpleNamespace(
        insured=SimpleNamespace(pay=SimpleNamespace(outside_tfr=Decimal("0.02")))
    )
    found = _never_in_tfr(Decimal(amount), ctx)  # type: ignore[arg-type]
    assert found == Decimal(part)


@pytest.mark.parametrize("insured", [None, SimpleNamespace(pay=None)])
def test_without_the_pay_of_the_month_nothing_is_known(insured: object) -> None:
    """No terms, or terms without the pay chain: nothing beside the amount."""
    ctx = SimpleNamespace(insured=insured)
    assert _never_in_tfr(Decimal(-100), ctx) == 0  # type: ignore[arg-type]


def test_cash_lines_keep_their_item_and_ledger_treatments() -> None:
    """An advance is taxable, not contributable; only the deduction changes TFR."""
    ctx = context()
    terms = present(ctx.insured)
    contract = load_ccnl("aziende-termali-federterme")
    allowance = next(
        a
        for level in contract.levels
        for a in level.fixed_allowances
        if a.absence_relevant and not a.tfr_relevant
    )
    pay = replace(
        present(terms.pay),
        chain=MonthlyPayChain(Decimal(980), Decimal(0), ((allowance, Decimal(20)),)),
    )
    effect = post_lines(
        (
            ("abs", Decimal(-100), "absence_deduction", Decimal(1)),
            ("mat", Decimal(30), "maternity_item", Decimal(2)),
            ("inj", Decimal(25), "work_injury_item", Decimal(3)),
            ("own", Decimal(20), "absence_integration_item", Decimal(4)),
            ("own2", Decimal(10), "absence_integration_item", Decimal(5)),
            ("zero", Decimal(0), "absence_integration_item", Decimal(6)),
        ),
        replace(ctx, insured=replace(terms, pay=pay)),
    )

    expected: list[tuple[str, type[object], int, str]] = [
        ("abs", AbsenceDeduction, 100, "it/deduction/absence"),
        ("mat", MaternityItem, 30, "it/indemnity/maternity"),
        ("inj", WorkInjuryItem, 25, "it/indemnity/work_injury"),
        ("own", AbsenceIntegrationItem, 20, "it/indemnity/absence_integration"),
        ("own2", AbsenceIntegrationItem, 10, "it/indemnity/absence_integration"),
    ]
    for days, (item, intent, (suffix, model, amount, policy)) in enumerate(
        zip(effect.items, effect.intents, expected, strict=True), start=1
    ):
        debit = suffix == "abs"
        assert type(item) is model
        assert isinstance(
            item,
            (AbsenceDeduction, AbsenceIntegrationItem, MaternityItem, WorkInjuryItem),
        )
        assert item.item_id == intent.source_item_id == f"evt0_{suffix}"
        assert item.competence_period == ctx.cp
        assert item.payment_date == date(2026, 3, 27)
        assert item.amount == intent.amount == amount
        assert item.quantity == 1
        assert item.absence_days == days
        assert intent.pay_item_kind == item.kind
        assert intent.policy_decision_id == policy
        assert intent.entry_id == f"{'deduction' if debit else 'cash'}_{item.item_id}"
        assert intent.account is (
            AccountKind.EMPLOYEE_DEDUCTIONS if debit else AccountKind.CASH_EARNINGS
        )
    assert effect.inps_delta == -100 + 20 + 10
    assert effect.irpef_delta == -100 + 30 + 25 + 20 + 10
    # The 20 / 1000 EDR share was never in TFR: remove 98, not 100.
    assert effect.tfr_delta == -98


@pytest.mark.parametrize("hours_in_month", [True, False])
def test_hourly_wages_are_not_deducted_twice(*, hours_in_month: bool) -> None:
    """An hourly agricultural worker loses only hours included in ordinary pay."""
    ctx = context(
        "cooperative-consorzi-agricoli",
        "5",
        WorkerCategory.OPERAIO,
        contract=FixedTerm(),
        hours_worked=80,
    )
    effect = post_lines(
        (
            ("abs", Decimal(-60), "absence_integration_item", Decimal(4)),
            ("own", Decimal(25), "absence_integration_item", Decimal(4)),
        ),
        ctx,
        hours_in_month=hours_in_month,
    )
    expected = -60 + 25 if hours_in_month else 25
    assert [item.amount for item in effect.items] == (
        [Decimal(60), Decimal(25)] if hours_in_month else [Decimal(25)]
    )
    assert effect.inps_delta == effect.irpef_delta == expected
    assert effect.tfr_delta == 0
