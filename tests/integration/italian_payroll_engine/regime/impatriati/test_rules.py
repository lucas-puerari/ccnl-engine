"""The impatriati regime (D.Lgs. 209/2023 art. 5) on the taxable of a run.

Hand computations: 50% of the covered income taxable, 40% with a minor
child; covered only within 600,000 EUR of income a year, the rest in full;
five tax periods from the year of the move.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_CENT = Decimal("0.01")
_MOVED = ImpatriatiRegime(date(2026, 1, 1), minor_child=False)
_CHILD = ImpatriatiRegime(date(2026, 1, 1), minor_child=True)


def _january(regime: ImpatriatiRegime | None) -> tuple[Decimal, frozenset[str]]:
    employment = replace(commercio_l4(), impatriati=regime)
    result = PayrollEngine.bundled().calculate_period(period(employment, 1))
    return result.closing_state.cash.earnings.taxable, frozenset(
        i.code for i in result.issues
    )


def test_a_payslip_takes_the_share_out_of_its_taxable() -> None:
    """Commercio level 4, January 2026: half taxable, 40% with a child."""
    full, _ = _january(None)
    half, codes = _january(_MOVED)
    child, _ = _january(_CHILD)
    unstated, unstated_codes = _january(ImpatriatiRegime(date(2026, 1, 1)))

    assert half == full - (full * Decimal("0.5")).quantize(_CENT, ROUND_HALF_UP)
    assert child == full - (full * Decimal("0.6")).quantize(_CENT, ROUND_HALF_UP)
    assert unstated == half
    assert "impatriati_minor_child_unknown" in unstated_codes
    assert "impatriati_minor_child_unknown" not in codes
