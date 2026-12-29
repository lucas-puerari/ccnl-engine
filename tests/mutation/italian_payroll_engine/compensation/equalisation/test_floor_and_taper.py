"""An elemento perequativo with a floor that tapers to nothing.

Metalmeccanica cooperative art. 13 from 2026: 500 EUR less the differential,
at least 200 while the differential is at most 650, then 850 less it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.models import EqualisationElement
from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from tests.mutation.italian_payroll_engine.compensation.equalisation import (
    test_multiple_yearly_elements as multiple,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_CCNL = load_ccnl("metalmeccanica-cooperative")
_TAPERED = _CCNL.parameters.equalisation_elements[0]


def _paid(
    hired: date,
    above: Decimal,
    *,
    year: int = 2026,
    part_time: bool = False,
    ccnl: CCNL = _CCNL,
) -> list[Decimal]:
    request = multiple._request(hired, year=year, part_time=part_time)
    vars(request)["level_code"] = "C3"
    vars(request)["prior_year"] = PriorYearTaxFacts(pay_above_ccnl=above)
    outcome = equalisation_outcome(request, ccnl, RunKind.REGULAR)
    return [event.amount for event in outcome.events]


@pytest.mark.parametrize(
    ("above", "paid"),
    [
        (Decimal(0), [Decimal("500.00")]),
        (Decimal(299), [Decimal("201.00")]),
        (Decimal(301), [Decimal("200.00")]),
        (Decimal(650), [Decimal("200.00")]),
        (Decimal(651), [Decimal("199.00")]),
        (Decimal(849), [Decimal("1.00")]),
        (Decimal(850), []),
    ],
)
def test_the_floor_holds_then_tapers(above: Decimal, paid: list[Decimal]) -> None:
    """500 less the differential, 200 at least up to 650, 850 less it after."""
    assert _paid(date(2020, 1, 1), above) == paid


def test_the_floor_follows_the_months_served() -> None:
    """Ten months of 2025: 500 x 10/12 - 300 = 116.67, floor 166.67."""
    assert _paid(date(2025, 3, 10), Decimal(300)) == [Decimal("166.67")]


def test_the_floor_follows_a_proportional_part_time() -> None:
    """Half time: 250 - 200 = 50 below the half floor of 100."""
    element = _TAPERED.model_copy(update={"part_time_proportional": True})
    ccnl = _CCNL.model_copy(
        update={
            "parameters": _CCNL.parameters.model_copy(
                update={
                    "equalisation_element": None,
                    "equalisation_elements": (element,),
                }
            )
        }
    )
    assert _paid(date(2020, 1, 1), Decimal(200), part_time=True, ccnl=ccnl) == [
        Decimal("100.00")
    ]


def test_the_last_year_closes_the_old_element() -> None:
    """2025 pays the 485 element, 2026 only the tapered one."""
    assert _paid(date(2020, 1, 1), Decimal(0), year=2025) == [Decimal("485.00")]
    assert _paid(date(2020, 1, 1), Decimal(0), year=2026) == [Decimal("500.00")]


@pytest.mark.parametrize("field", ["floor", "taper_until"])
def test_floor_and_taper_come_together(field: str) -> None:
    """One without the other is refused."""
    data = _TAPERED.model_dump() | {"floor": None, "taper_until": None, field: 1}
    with pytest.raises(ValidationError, match="come together"):
        EqualisationElement.model_validate(data)
