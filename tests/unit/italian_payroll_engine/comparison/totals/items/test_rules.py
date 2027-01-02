"""Boundary and validation rules for provider payslip items."""

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.comparison.totals.items.rules import (
    ProviderItem,
    unreconciled_items,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ResultBuilder,
    salary_item,
)


def test_blank_code_is_rejected() -> None:
    """A provider item must have a nonblank code."""
    with pytest.raises(InvalidInputError):
        ProviderItem("  ", "item", Decimal(1), "fund")


@pytest.mark.parametrize("field", ["code", "description", "amount"])
def test_invalid_field_identifies_path_and_feature(field: str) -> None:
    """Type validation identifies the rejected field and comparison feature."""
    values: dict[str, object] = {
        "code": "X",
        "description": "item",
        "amount": Decimal(1),
        "category": "fund",
    }
    values[field] = None
    with pytest.raises(InvalidInputError) as error:
        ProviderItem(**values)  # type: ignore[arg-type]
    assert error.value.field == f"ProviderItem.{field}"
    assert error.value.feature == "compare_totals"


def test_unknown_category_reports_context() -> None:
    """Unknown categories report their input path, feature and allowed choices."""
    with pytest.raises(InvalidInputError) as error:
        ProviderItem("X", "item", Decimal(1), "unknown")  # type: ignore[arg-type]
    assert error.value.field == "ProviderItem.category"
    assert error.value.feature == "compare_totals"
    assert str(error.value) == (
        "unknown category 'unknown'; one of "
        "['charge', 'fund', 'other', 'tfr_final_withholding', 'una_tantum']"
    )


def test_missing_total_reports_context() -> None:
    """An other item needs a total and reports the available totals."""
    with pytest.raises(InvalidInputError) as error:
        ProviderItem("X", "item", Decimal(1), "other")
    assert error.value.field == "ProviderItem.total"
    assert error.value.feature == "compare_totals"
    assert str(error.value) == (
        "the item needs a total among base_salary, gross, employee_contributions, "
        "employer_contributions, tax, net, tfr, employer_cost; got None"
    )


@pytest.mark.parametrize(
    ("amount", "matched"),
    [("-100.00", True), ("-100.01", True), ("-100.02", False)],
)
def test_matching_ignores_sign_and_includes_the_tolerance_limit(
    amount: str, *, matched: bool
) -> None:
    """Provider posting signs may differ; a cent off matches, two cents do not."""
    result = ResultBuilder(pay_items=(salary_item("salary", Decimal(100)),)).build()
    item = ProviderItem("BASE", "Base", Decimal(amount), "other", "base_salary")
    found = unreconciled_items(result, (item,), Decimal("0.01"))
    if matched:
        assert not found
    else:
        (outstanding,) = found
        assert (outstanding.item, outstanding.total, outstanding.reason) == (
            item,
            "base_salary",
            "rule_absent",
        )


def test_fund_fact_and_explicit_ccnl_exclusion_have_different_reasons() -> None:
    """Only a relevant missing fact or final nil decision explains an unmatched item."""
    result = replace(
        ResultBuilder().build(),
        issues=(
            CalculationIssue(
                "contractual_funds_unknown",
                "State fund membership.",
                CalculationStatus.INCOMPLETE,
                fact="contractual_funds",
                capability="contractual_funds",
            ),
        ),
        decisions=(
            CalculationDecision(
                "una_tantum",
                CalculationStatus.FINAL,
                "not_due",
                "ccnl:una_tantum",
                "1",
                amount=Decimal(0),
            ),
            CalculationDecision(
                "art15_deductions",
                CalculationStatus.FINAL,
                "applied",
                "ccnl:art15",
                "1",
                amount=Decimal(4),
            ),
        ),
    )
    items = (
        ProviderItem("ONEOFF", "One-off", Decimal(51), "una_tantum"),
        ProviderItem("FUND", "Fund share", Decimal(17), "fund"),
        ProviderItem("CHARGE", "Charge", Decimal(3), "charge"),
    )
    assert [
        (entry.item.code, entry.total, entry.reason)
        for entry in unreconciled_items(result, items, Decimal(0))
    ] == [
        ("ONEOFF", "gross", "excluded_by_ccnl"),
        ("FUND", "net", "fact_missing"),
        ("CHARGE", "net", "rule_absent"),
    ]
