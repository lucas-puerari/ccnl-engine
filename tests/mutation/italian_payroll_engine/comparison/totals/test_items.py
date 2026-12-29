"""Items of a provider payslip the run does not reconcile, with the reason.

Commercio level 4, January 2026, compared with a provider payslip that
also prints a garnishment on the final TFR, the worker share of a fund and
a charge: the base salary matches a pay item, the others are reported
with the total they move and why the engine has no counterpart.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollEngine
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.results import ProviderItem, compare_totals
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_ENGINE = PayrollEngine.bundled()
_STATED = _ENGINE.calculate_period(period(commercio_l4(), 1))
_UNSTATED = _ENGINE.calculate_period(
    replace(
        period(commercio_l4(), 1), employer=EmployerProfile(headcount=Headcount(50))
    )
)
_BASE = next(i.amount for i in _STATED.pay_items if i.kind == "base_salary_earning")


def _item(
    category: str, amount: str = "37.13", total: str | None = None
) -> ProviderItem:
    return ProviderItem("X1", "voce", Decimal(amount), category, total)  # type: ignore[arg-type]


def _unreconciled(result: object, *items: ProviderItem) -> list[tuple[str, str, str]]:
    comparison = compare_totals(
        result,  # type: ignore[arg-type]
        {"gross": Decimal(0)},
        provider_items=items,
    )
    return [(u.item.category, u.total, u.reason) for u in comparison.unreconciled]


def test_an_item_the_run_pays_is_reconciled() -> None:
    """The base salary of the provider matches the run's: nothing reported."""
    assert _unreconciled(_STATED, _item("other", str(_BASE), "base_salary")) == []


def test_each_unmatched_item_names_its_total_and_reason() -> None:
    """Garnishment on the TFR and a charge: no rule; a fund: its fact missing."""
    assert _unreconciled(
        _UNSTATED,
        _item("tfr_final_withholding"),
        _item("fund"),
        _item("charge"),
    ) == [
        ("tfr_final_withholding", "net", "rule_absent"),
        ("fund", "net", "fact_missing"),
        ("charge", "net", "rule_absent"),
    ]


def test_a_capability_the_ccnl_excludes_is_told_apart() -> None:
    """A final decision of no amount on the una tantum: excluded by the CCNL."""
    excluded = CalculationDecision(
        capability="una_tantum",
        status=CalculationStatus.FINAL,
        reason_code="not_due",
        rule="ccnl",
        rule_version="1",
        inputs={},
        amount=Decimal(0),
    )
    result = replace(_STATED, decisions=(*_STATED.decisions, excluded))
    assert _unreconciled(result, _item("una_tantum")) == [
        ("una_tantum", "gross", "excluded_by_ccnl")
    ]


def test_a_comparison_without_items_reports_none() -> None:
    """The items are optional: totals alone report nothing unreconciled."""
    assert compare_totals(_STATED, {"gross": Decimal(0)}).unreconciled == ()


@pytest.mark.parametrize(
    ("category", "total"),
    [("unknown", None), ("other", None), ("fund", "neither")],
)
def test_an_item_needs_a_known_category_and_total(
    category: str, total: str | None
) -> None:
    """``other`` names its total; a total must be one of the totals."""
    with pytest.raises(InvalidInputError):
        _item(category, total=total)
