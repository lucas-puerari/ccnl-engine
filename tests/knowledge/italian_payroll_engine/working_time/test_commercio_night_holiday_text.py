"""Commercio art. 152, overtime at night on a holiday (PDF pp. 181-182, 2026).

The holiday has 30% and the night 50%: "Le varie maggiorazioni previste dal
presente articolo non sono cumulabili tra loro".  The text does not say which
of the two is due: the higher one is, a declared reading.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("commercio-confcommercio")

_FOUR = Decimal(4)
_SUNDAY, _EASTER_MONDAY = date(2026, 3, 8), date(2026, 4, 6)
_SUPERMINIMO = (
    IndividualElement(
        "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
    ),
)


@pytest.mark.parametrize(
    ("day", "kind"),
    [
        (_EASTER_MONDAY, OvertimeKind.NIGHT_HOLIDAY),
        (_SUNDAY, OvertimeKind.NIGHT_SUNDAY),
    ],
    ids=["holiday", "sunday"],
)
@pytest.mark.parametrize(
    ("level", "monthly", "plain", "superminimo"),
    [
        ("4", "1823.00", "65.11", "69.87"),
        ("Q", "3035.14", "108.40", "113.16"),
        ("OV1", "1748.04", "62.43", "67.19"),
    ],
    ids=["4", "Q", "OV1"],
)
def test_four_hours_at_night(
    day: date,
    kind: OvertimeKind,
    level: str,
    monthly: str,
    plain: str,
    superminimo: str,
) -> None:
    """4 x 1/168 x 150%; the premium leaves the superminimo out (art. 210)."""
    event = OvertimeEvent(day, _FOUR, kind=kind)
    for elements, extra, amount in (
        ((), Decimal(0), plain),
        (_SUPERMINIMO, Decimal(200), superminimo),
    ):
        result = commercio_run(
            event, month=day.month, level_code=level, individual_elements=elements
        )
        (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

        assert paid == Decimal(amount)
        assert result.period_gross - paid == Decimal(monthly) + extra
