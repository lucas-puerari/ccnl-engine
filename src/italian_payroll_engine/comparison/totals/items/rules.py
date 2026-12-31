"""Items of another payslip the engine does not reconcile, with the reason.

A payroll provider's payslip can carry items the engine leaves out: a
withholding on the final TFR (a garnishment or a salary assignment), the
share of a fund, an una tantum, a charge deducted for the worker.  Comparing
totals alone hides them in a difference.  Each item the caller lists is
matched against the pay items of the run by amount; one that matches none
is reported with the total it moves and why the engine has no counterpart:
a fact the run is missing, a rule the engine does not apply, or a CCNL that
excludes it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Final, Literal

from italian_payroll_engine.comparison.totals.models import TOTALS
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_decimal, require_str

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["ProviderItem", "UnreconciledItem", "unreconciled_items"]

_FEATURE = "compare_totals"
type ItemCategory = Literal[
    "tfr_final_withholding", "fund", "una_tantum", "charge", "other"
]
type UnreconciledReason = Literal["fact_missing", "excluded_by_ccnl", "rule_absent"]

#: The capabilities of the engine an item of each category belongs to.
CAPABILITIES: Final[dict[str, frozenset[str]]] = {
    "tfr_final_withholding": frozenset({"personal_withholdings", "termination_tfr"}),
    "fund": frozenset({"contractual_funds", "bilateral_funds"}),
    "una_tantum": frozenset({"una_tantum"}),
    "charge": frozenset({"art15_deductions"}),
    "other": frozenset(),
}
#: The total an item of each category moves, unless the caller says.
DEFAULT_TOTAL: Final[dict[str, str]] = {
    "tfr_final_withholding": "net",
    "fund": "net",
    "una_tantum": "gross",
    "charge": "net",
}


@dataclass(frozen=True)
class ProviderItem:
    """One item of the other payslip.

    Attributes:
        code: The provider's code of the item.
        description: Its description on the payslip.
        amount: Its amount, as printed (a withholding positive).
        category: What it is, for the reason it is not reconciled.
        total: The total it moves, a key of the totals; ``None`` takes the
            default of the category (``other`` needs one).

    Raises:
        InvalidInputError: When a field is not of its type, the category or
            the total is unknown, or an ``other`` item names no total.
    """

    code: str
    description: str
    amount: Decimal
    category: ItemCategory
    total: str | None = None

    def __post_init__(self) -> None:  # noqa: D105
        path = "ProviderItem"
        require_str(self.code, f"{path}.code", feature=_FEATURE, non_blank=True)
        require_str(self.description, f"{path}.description", feature=_FEATURE)
        require_decimal(self.amount, f"{path}.amount", feature=_FEATURE)
        if self.category not in CAPABILITIES:
            msg = f"unknown category {self.category!r}; one of {sorted(CAPABILITIES)}"
            raise InvalidInputError(msg, field=f"{path}.category", feature=_FEATURE)
        total = self.total or DEFAULT_TOTAL.get(self.category)
        if total not in TOTALS:
            msg = f"the item needs a total among {', '.join(TOTALS)}; got {total!r}"
            raise InvalidInputError(msg, field=f"{path}.total", feature=_FEATURE)
        object.__setattr__(self, "total", total)


@dataclass(frozen=True)
class UnreconciledItem:
    """An item of the other payslip the run has no counterpart of.

    Attributes:
        item: The item.
        total: The total it moves.
        reason: ``fact_missing`` when the run lacks a fact of its capability,
            ``excluded_by_ccnl`` when the run decided the capability excludes
            the worker (a final decision with no amount), else
            ``rule_absent``: the engine applies no rule for it.
    """

    item: ProviderItem
    total: str
    reason: UnreconciledReason


def unreconciled_items(
    result: PeriodResult, items: tuple[ProviderItem, ...], tolerance: Decimal
) -> tuple[UnreconciledItem, ...]:
    """Return the items no pay item of ``result`` matches by amount.

    Returns:
        One entry per item without a pay item of the same absolute amount
        within ``tolerance``, in the order given, with its total and reason.
    """
    amounts = [abs(i.amount) for i in result.pay_items]
    return tuple(
        UnreconciledItem(item, str(item.total), _reason(result, item))
        for item in items
        if not any(abs(abs(item.amount) - a) <= tolerance for a in amounts)
    )


def _reason(result: PeriodResult, item: ProviderItem) -> UnreconciledReason:
    capabilities = CAPABILITIES[item.category]
    if any(i.capability in capabilities and i.fact for i in result.issues):
        return "fact_missing"
    if any(
        d.capability in capabilities
        and d.status is CalculationStatus.FINAL
        and not d.amount
        for d in result.decisions
    ):
        return "excluded_by_ccnl"
    return "rule_absent"
