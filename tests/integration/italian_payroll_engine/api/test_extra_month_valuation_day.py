"""An extra month is valued at the terms in force when its clause says.

Commercio art. 221: the quattordicesima takes the retribuzione in atto on
30 June. A level 4 impiegato promoted to level 3 on 1, 15 or 30 June has
six twelfths at the level 3 pay on 30 June in every case.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_PROMOTED_FOURTEENTH = Decimal("991.96")


def _fourteenth(promoted_on: date, paid_on: date | None = None) -> tuple[Decimal, bool]:
    plan = year(
        commercio_l4(),
        changes=(EmploymentChange(promoted_on, level_code="3"),),
        payment_dates=None if paid_on is None else {"2026-06-fourteenth": paid_on},
    )
    result = PayrollEngine.bundled().calculate_competence_year(plan)
    run = next(
        r
        for r in result.period_results
        if r.run is not None and r.run.run_id == "2026-06-fourteenth"
    )
    return run.period_gross, run.is_payable


@pytest.mark.parametrize("day", [1, 15, 30])
def test_a_june_promotion_prices_the_whole_fourteenth(day: int) -> None:
    """Six twelfths at level 3, whatever the day of June."""
    gross, payable = _fourteenth(date(2026, 6, day))

    assert gross == _PROMOTED_FOURTEENTH
    assert payable


def test_a_july_promotion_leaves_the_fourteenth_at_level_4() -> None:
    """After 30 June the promotion does not reach the quattordicesima."""
    gross, _ = _fourteenth(date(2026, 7, 1))

    assert gross == Decimal("891.88")


def test_an_advance_keeps_the_pay_in_force_on_30_june() -> None:
    """Paid on 18 June, promoted on 25 June: still six twelfths at level 3."""
    gross, payable = _fourteenth(date(2026, 6, 25), paid_on=date(2026, 6, 18))

    assert gross == _PROMOTED_FOURTEENTH
    assert payable
