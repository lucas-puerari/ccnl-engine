"""Chimica art. 32 (renewal of 15 April 2025, PDF p. 38): parental leave.

"le assenze dal lavoro per maternità, paternità o per congedi parentali [...]
sono computate agli effetti di tutti gli istituti contrattuali": the nine
months and the first two years of the text of 2018 are struck out.  D1,
employed from 1 January to 31 March 2026: 2,360.26 x 3 / 12 = 590.07 of
thirteenth, whether March is worked or in leave.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_ACCRUED = ("extra_month_thirteenth", "leave_ferie", "leave_rol", "leave_ex_festivita")


def _accrued(*events: ParentalLeaveEvent) -> dict[str, str]:
    result = month(3, hired=date(2026, 1, 1), ended=date(2026, 3, 31), events=events)
    return {
        i.item_id.split("_2026")[0]: str(i.amount)
        for i in result.pay_items
        if i.item_id.startswith(_ACCRUED)
    }


def test_a_month_of_parental_leave_accrues_everything() -> None:
    """A child of fourteen months: the thirteenth, the ferie and the permits."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2025, 1, 10),
        ParentalLeaveTaken(0, 0, 0),
    )

    assert _accrued(leave) == _accrued()
    assert _accrued(leave)["extra_month_thirteenth"] == "590.07"
