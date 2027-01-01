"""Reading comparison totals from pay items and ledger accounts."""

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.comparison.totals.models import (
    TotalDifference,
    TotalsComparison,
    read_total,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import BonusEarning
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    COMPETENCE,
    PAYMENT_DATE,
    ResultBuilder,
    ledger_entry,
    salary_item,
)


def _comparison(*within: bool) -> TotalsComparison:
    differences = tuple(
        TotalDifference("tax", Decimal(100), Decimal(100), Decimal(0), flag)
        for flag in within
    )
    return TotalsComparison(differences, ("base_salary",), Decimal("0.01"), False)


def test_one_total_outside_the_tolerance_is_not_a_match() -> None:
    """A total within the tolerance does not make up for one outside."""
    assert _comparison(True, False).matches is False


def test_totals_within_the_tolerance_match_whatever_else() -> None:
    """A total not compared and a result not payable do not change it."""
    assert _comparison(True, True).matches is True


def test_read_tax_nets_refunds_but_not_credits_or_contributions() -> None:
    """Ordinary, local, substitute and separate tax count; refunds are subtracted."""
    entries = tuple(
        ledger_entry(str(index), account, Decimal(amount))
        for index, (account, amount) in enumerate((
            (AccountKind.ORDINARY_TAX, 120),
            (AccountKind.SURTAX, 15),
            (AccountKind.SUBSTITUTE_TAX, 12),
            (AccountKind.SEPARATE_TAX, 7),
            (AccountKind.TAX_REFUNDS, 19),
            (AccountKind.SURTAX_REFUNDS, 3),
            (AccountKind.CREDITS, 8),
            (AccountKind.EMPLOYEE_CONTRIBUTIONS, 14),
        ))
    )
    result = ResultBuilder(ledger_entries=entries).build()
    assert read_total(result, "tax") == 120 + 15 + 12 + 7 - 19 - 3
    assert read_total(result, "employee_contributions") == 14


def test_read_base_salary_excludes_the_bonus() -> None:
    """The table base counts in base salary, whereas the cash bonus only adds gross."""
    salary = salary_item("salary", Decimal(1800))
    bonus = BonusEarning(
        item_id="bonus",
        competence_period=COMPETENCE,
        payment_date=PAYMENT_DATE,
        quantity=Decimal(1),
        amount=Decimal(200),
    )
    result = replace(
        ResultBuilder(period_gross=Decimal(2000)).build(), pay_items=(salary, bonus)
    )
    assert read_total(result, "base_salary") == 1800
    assert read_total(result, "gross") == 1800 + 200
