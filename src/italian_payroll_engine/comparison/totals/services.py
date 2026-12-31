"""Compare the totals of a run with the payslip of another payroll."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.amount.policies import in_engine_context
from italian_payroll_engine.comparison.totals.items.rules import (
    ProviderItem,
    unreconciled_items,
)
from italian_payroll_engine.comparison.totals.models import (
    TOTALS,
    TotalDifference,
    TotalsComparison,
    read_total,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_decimal

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["compare_totals"]

_CENT = Decimal("0.01")
_FEATURE = "compare_totals"


@in_engine_context
def compare_totals(
    result: PeriodResult,
    expected: Mapping[str, Decimal],
    *,
    tolerance: Decimal = _CENT,
    provider_items: tuple[ProviderItem, ...] = (),
) -> TotalsComparison:
    """Compare the totals of ``result`` with ``expected``, at ``tolerance``.

    The other output is, for example, the payslip a payroll provider
    computed from the same facts: build the request with
    :func:`~italian_payroll_engine.inputs.request_from_json` or the input types, run
    it, and pass the provider's totals.  Only the totals named in
    ``expected`` are compared; see the perimeter of each in the trust pages.

    A total is within tolerance when its absolute difference from the
    supplied value is at most ``tolerance``.  ``matches`` is therefore a
    statement about the supplied values only: the totals left out are
    listed in ``not_compared``, and a run that matches every supplied total
    can still carry blockers (``payable`` false; read ``result.blockers``).
    An empty ``expected`` is rejected, so that a provider row whose columns
    were all dropped never reads as a successful comparison.

    Args:
        result: A run of the engine.
        expected: The other output's value of each total to compare, keyed
            by a name of
            :data:`~italian_payroll_engine.comparison.totals.models.TOTALS`.
        tolerance: The largest absolute difference that counts as a match.
        provider_items: Items of the other payslip to look for in the run
            (a withholding on the final TFR, a fund, an una tantum, a
            charge); those no pay item matches are reported.

    Returns:
        One difference per total, in the order of ``expected``, the totals
        not compared, whether the engine's result is payable, and the
        provider items left unreconciled.

    Raises:
        InvalidInputError: When ``expected`` is empty, a name is not a
            total, a value is not a ``Decimal``, or the tolerance is
            negative.
    """
    if not expected:
        msg = f"no total to compare; totals: {', '.join(TOTALS)}"
        raise InvalidInputError(msg, field="expected", feature=_FEATURE)
    unknown = sorted(set(expected) - set(TOTALS))
    if unknown:
        msg = f"not a total: {', '.join(unknown)}; totals: {', '.join(TOTALS)}"
        raise InvalidInputError(msg, field="expected", feature=_FEATURE)
    require_decimal(tolerance, "tolerance", feature=_FEATURE, minimum=Decimal(0))
    differences = []
    for total, value in expected.items():
        require_decimal(value, f"expected.{total}", feature=_FEATURE)
        engine = read_total(result, total)
        gap = engine - value
        differences.append(
            TotalDifference(total, engine, value, gap, abs(gap) <= tolerance)
        )
    not_compared = tuple(total for total in TOTALS if total not in expected)
    return TotalsComparison(
        tuple(differences),
        not_compared,
        tolerance,
        result.is_payable,
        unreconciled_items(result, provider_items, tolerance),
    )
