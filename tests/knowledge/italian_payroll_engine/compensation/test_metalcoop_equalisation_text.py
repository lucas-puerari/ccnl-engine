"""Metalmeccanica cooperative Sez. Quarta Tit. IV art. 13 (p. 113).

"A decorrere dal 1° gennaio 2026: A) l'elemento perequativo è elevato a 500
euro lordi annui; B) ... sia inferiore o uguale a 650 euro lordi annui, verrà
riconosciuto un elemento perequativo annuo lordo non inferiore ad € 200 ...
C) ... superiore a 650€ lordi annui, ma inferiore a 850€ lordi annui ...
la differenza tra 850€ ed il differenziale calcolato."

The examples of the clause: a differential of 130 pays 370, 300 pays 200,
325 pays 200 (175 raised to the floor), 700 pays 150. June 2025 still pays
485 less the differential.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from tests.mutation.italian_payroll_engine.compensation.equalisation import (
    test_multiple_yearly_elements as multiple,
)

pytestmark = pytest.mark.census("metalmeccanica-cooperative")

_CCNL = load_ccnl("metalmeccanica-cooperative")


def _june(year: int, above: Decimal) -> list[Decimal]:
    request = multiple._request(date(2020, 1, 1), year=year)
    vars(request)["level_code"] = "C3"
    vars(request)["prior_year"] = PriorYearTaxFacts(pay_above_ccnl=above)
    outcome = equalisation_outcome(request, _CCNL, RunKind.REGULAR)
    return [event.amount for event in outcome.events]


@pytest.mark.parametrize(
    ("above", "paid"),
    [("0", "500.00"), ("130", "370.00"), ("300", "200.00"), ("325", "200.00")],
    ids=["no-differential", "example-130", "example-300", "example-325"],
)
def test_up_to_650_the_element_is_at_least_200(above: str, paid: str) -> None:
    """500 less the differential, never below 200."""
    assert _june(2026, Decimal(above)) == [Decimal(paid)]


@pytest.mark.parametrize(
    ("above", "paid"),
    [("700", ["150.00"]), ("850", [])],
    ids=["example-700", "from-850"],
)
def test_from_650_to_850_it_pays_850_less_the_differential(
    above: str, paid: list[str]
) -> None:
    """850 less the differential, nothing from 850."""
    assert _june(2026, Decimal(above)) == [Decimal(p) for p in paid]


def test_june_2025_pays_485() -> None:
    """485 less a differential of 130: 355."""
    assert _june(2025, Decimal(130)) == [Decimal("355.00")]
