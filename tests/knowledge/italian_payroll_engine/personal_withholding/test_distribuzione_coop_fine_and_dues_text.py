"""Distribuzione cooperativa: the fine and the union dues.

Art. 208 c. 1 III (CNEL 92765, p. 107): "multa nella misura non eccedente
l'importo di quattro ore di retribuzione".  Art. 18 (CNEL 183889, p. 9): the
firm withholds the dues of the workers "che ne facciano richiesta".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    items,
    run,
)

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")


@pytest.mark.parametrize(("fine", "withheld"), [("40", "40"), ("60", "42.76")])
def test_the_fine_stops_at_four_hours(fine: str, withheld: str) -> None:
    """4 x 1,764.02 / 165 = 42.76, off the net; the gross does not move."""
    result = run(3, DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine)))

    assert items(result, "fine") == {"disciplinary_fine": Decimal(withheld)}
    assert result.period_gross == Decimal("1764.02")


def test_the_dues_of_the_delegation_are_withheld() -> None:
    """17.00 a month stated on the delegation: 17.00 less on the net."""
    result = run(
        3,
        employment={
            "union_dues_from": date(2026, 1, 1),
            "union_dues_amount": Decimal(17),
        },
    )

    assert items(result, "union_dues") == {"union_dues": Decimal("17.00")}
    assert run(3).period_net - result.period_net == Decimal("17.00")
