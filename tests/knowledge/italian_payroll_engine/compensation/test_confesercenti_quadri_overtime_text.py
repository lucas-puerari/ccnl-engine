"""Confesercenti arts. 129 and 149 (text of 2026, pp. 107 and 115): the quadri.

"ai Quadri si applicano le disposizioni di cui all'art. 149": beyond the normal
hours "non è dovuto alcun compenso speciale salvo per i servizi di notte o nei
giorni festivi", "la sola maggiorazione del 30%" on the Sunday hours, the hour
and 30% on a holiday, the hour and 50% at night.

A quadro at 3,035.14 a month (2,984.22 and two scatti of 25.46): an hour is
3,035.14 / 168 = 18.0663.  Four hours: nothing on a weekday, 21.68 on a Sunday,
93.94 on a holiday, 108.40 at night.  A superminimo of 168.00 is no part of the
normale retribuzione of art. 210, on which art. 149 measures the 30%: 21.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("kind", "month", "day", "amount"),
    [
        (OvertimeKind.WEEKDAY, 3, 10, "0"),
        (OvertimeKind.SUNDAY, 3, 8, "21.68"),
        (OvertimeKind.HOLIDAY, 4, 6, "93.94"),
        (OvertimeKind.NIGHT, 3, 10, "108.40"),
    ],
)
def test_the_overtime_of_a_quadro(
    kind: OvertimeKind, month: int, day: int, amount: str
) -> None:
    """Four hours of each kind."""
    result = commercio_run(
        OvertimeEvent(date(2026, month, day), Decimal(4), kind=kind),
        month=month,
        ccnl_id="terziario-confesercenti",
        level_code="Q",
        category=WorkerCategory.QUADRO,
    )

    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal(amount)
    ]


@pytest.mark.census("terziario-confesercenti")
def test_the_superminimo_is_out_of_the_sunday_premium() -> None:
    """Art. 149: "la quota oraria della normale retribuzione di cui all'art. 210"."""
    result = commercio_run(
        OvertimeEvent(date(2026, 3, 8), Decimal(4), kind=OvertimeKind.SUNDAY),
        ccnl_id="terziario-confesercenti",
        level_code="Q",
        category=WorkerCategory.QUADRO,
        individual_elements=(
            IndividualElement(
                "superminimo", Decimal(168), absorbable=False, as_of=date(2026, 1, 1)
            ),
        ),
    )

    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("21.68")
    ]
