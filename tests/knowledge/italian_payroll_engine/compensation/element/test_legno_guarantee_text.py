"""Legno arredamento: the guarantee element of art. 39.2 (2020, PDF p. 45).

"A valere dal 1° luglio 2020 l'elemento di garanzia retributivo sarà pari a €
25", "mensili per 12 mensilità", for the workers of firms "prive di
contrattazione di secondo livello e che non percepiscono altri trattamenti
retributivi individuali o collettivi [...] fino a concorrenza dello stesso";
"omnicomprensivi di tutti gli istituti" and out of the TFR.

AS2, September 2026: 2,333.39 without it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.legno_cases import events_paid, month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_UNKNOWN = "second_level_premium_unknown"


def _paid(merit: str | None, *, second_level: bool | None) -> tuple[Decimal, bool]:
    elements = () if merit is None else (IndividualElement("merito", Decimal(merit)),)
    result = month(
        "AS2",
        (2026, 9),
        second_level=second_level,
        employment={"individual_elements": elements},
    )
    return result.period_gross, _UNKNOWN in {n.code for n in result.notices}


@pytest.mark.parametrize(
    ("second_level", "merit", "gross", "notice"),
    [
        pytest.param(False, None, "2358.39", False, id="no-agreement"),
        pytest.param(True, None, "2333.39", False, id="agreement"),
        pytest.param(None, None, "2358.39", True, id="unstated"),
        pytest.param(False, "10.00", "2358.39", False, id="part-absorbed"),
        pytest.param(False, "40.00", "2373.39", False, id="absorbed"),
    ],
)
def test_the_guarantee_of_25_euro(
    second_level: bool | None, merit: str | None, gross: str, *, notice: bool
) -> None:
    """2,333.39 + 25.00; merit of 10.00 leaves 15.00 of it, 40.00 none."""
    assert _paid(merit, second_level=second_level) == (Decimal(gross), notice)


def test_the_guarantee_stays_out_of_hour_and_tfr() -> None:
    """Ten overtime hours pay 174.16, as in a firm without the element.

    TFR: 2,333.39 / 13.5 = 172.84 less 0.5% of the INPS base, 2,333 and with
    the element 2,358: 161.17 and 161.05.
    """
    event = OvertimeEvent(date(2026, 9, 9), Decimal(10))
    hours = month("AS2", (2026, 9), event, second_level=False)
    quotas = [
        next(i.amount for i in result.pay_items if i.item_id.startswith("tfr_"))
        for result in (
            month("AS2", (2026, 9), second_level=agreed) for agreed in (True, False)
        )
    ]

    assert events_paid(hours) == [Decimal("174.16")]
    assert quotas == [Decimal("161.17"), Decimal("161.05")]
