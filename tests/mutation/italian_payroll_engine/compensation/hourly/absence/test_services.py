"""The accrual of a run without hours worked, net of its real withholdings.

A run of contribution base 1,000 with 100 of employee contributions and
an IRPEF of 180 on a taxable of 1,800: a gross accrual of 200 bears 200 x
100 / 1,000 = 20 of contributions and (200 - 20) x 180 / 1,800 = 18 of
IRPEF, and accrues 162.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.compensation.hourly.absence.handlers import (
    ACCRUAL_ITEM,
    ACCRUED_ON_ABSENCE,
)
from italian_payroll_engine.compensation.hourly.absence.services import (
    RunWithholdings,
    attribute_accruals,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    EmployeeWithholdingItem,
)

_RUN = RunWithholdings(
    contribution_base=Decimal(1000),
    employee_contributions=Decimal(100),
    taxable=Decimal(1800),
    irpef=Decimal(180),
)
_CP = CompetencePeriod(year=2026, month=1)
_PAID = date(2026, 1, 27)


def _decision(
    amount: Decimal | None = Decimal(200),
    reason: str = ACCRUED_ON_ABSENCE,
    item: str | None = "acc",
) -> CalculationDecision:
    inputs: dict[str, Decimal | str] = {"rate": Decimal("0.185")}
    if item is not None:
        inputs[ACCRUAL_ITEM] = item
    return CalculationDecision(
        capability="sickness",
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="r",
        rule_version="1",
        inputs=inputs,
        amount=amount,
    )


def _item(item_id: str) -> EmployeeWithholdingItem:
    return EmployeeWithholdingItem(
        item_id=item_id,
        competence_period=_CP,
        payment_date=_PAID,
        quantity=Decimal(1),
        amount=Decimal("28.40"),
    )


def _entry(item_id: str) -> LedgerEntry:
    return LedgerEntry(
        entry_id=f"withheld_{item_id}",
        competence_period=_CP,
        payment_date=_PAID,
        pay_item_id=item_id,
        pay_item_kind="employee_withholding_item",
        account=AccountKind.BILATERAL_FUND_EMPLOYEE,
        amount=Decimal("28.40"),
        source_item_id=item_id,
    )


def test_shares_are_pro_rata_on_the_bases() -> None:
    """20 of contributions, 18 of IRPEF on a gross of 200."""
    assert _RUN.shares(Decimal(200)) == (Decimal("20.00"), Decimal("18.00"))


def test_shares_round_each_to_the_cent() -> None:
    """33.33 x 100 / 1,000 = 3.333; 29.997 x 0.1 = 2.9997."""
    assert _RUN.shares(Decimal("33.33")) == (Decimal("3.33"), Decimal("3.00"))


def test_no_contribution_base_bears_no_contributions() -> None:
    """A zero base divides nothing; the IRPEF falls on the whole gross."""
    run = RunWithholdings(Decimal(0), Decimal(0), Decimal(1800), Decimal(180))

    assert run.shares(Decimal(200)) == (Decimal(0), Decimal("20.00"))


def test_no_taxable_or_a_refund_bears_no_irpef() -> None:
    """A zero taxable or a negative IRPEF attributes no IRPEF."""
    none = RunWithholdings(Decimal(1000), Decimal(100), Decimal(0), Decimal(0))
    refund = RunWithholdings(Decimal(1000), Decimal(100), Decimal(1800), Decimal(-50))

    assert none.shares(Decimal(200)) == (Decimal("20.00"), Decimal(0))
    assert refund.shares(Decimal(200)) == (Decimal("20.00"), Decimal(0))


def test_the_named_accrual_is_set_on_item_entry_and_decision() -> None:
    """The accrual 200 - 20 - 18 = 162 replaces the conventional 28.40."""
    done = attribute_accruals(
        (_decision(),), (_item("acc"), _item("other")), (_entry("acc"),), _RUN
    )

    assert [i.amount for i in done.items] == [Decimal("162.00"), Decimal("28.40")]
    assert [e.amount for e in done.entries] == [Decimal("162.00")]
    (decision,) = done.decisions
    assert decision.inputs == {
        "rate": Decimal("0.185"),
        ACCRUAL_ITEM: "acc",
        "withholdings": "real",
        "employee_contributions": Decimal("20.00"),
        "irpef": Decimal("18.00"),
        "accrual": Decimal("162.00"),
    }
    assert decision.amount == Decimal(200)


def test_the_accrual_never_goes_below_zero() -> None:
    """An IRPEF above the taxable (a conguaglio) leaves nothing to accrue."""
    run = RunWithholdings(Decimal(1000), Decimal(100), Decimal(100), Decimal(500))

    done = attribute_accruals((_decision(),), (_item("acc"),), (), run)

    assert done.items[0].amount == Decimal(0)


def test_a_decision_without_an_amount_accrues_nothing() -> None:
    """No gross amount, no accrual."""
    done = attribute_accruals((_decision(amount=None),), (_item("acc"),), (), _RUN)

    assert done.items[0].amount == Decimal(0)


def test_other_decisions_are_left_alone() -> None:
    """No accrual named: nothing changes."""
    unnamed = _decision(item=None)

    done = attribute_accruals((unnamed,), (_item("acc"),), (_entry("acc"),), _RUN)

    assert done.decisions == (unnamed,)
    assert done.items[0].amount == Decimal("28.40")
    assert done.entries[0].amount == Decimal("28.40")
