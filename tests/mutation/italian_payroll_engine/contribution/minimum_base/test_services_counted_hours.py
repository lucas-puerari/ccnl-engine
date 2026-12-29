"""The INPS minimum of a run paid the hours of the calendar (Portieri, B4).

February 2026 has 24 days from Monday to Saturday: 24 x 58.13 = 1,395.12, to the
euro 1,395.00.  A month of fewer hours than the calendar's does not say why.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from tests.knowledge.italian_payroll_engine.portieri_cases import month


@pytest.mark.parametrize(
    ("stated", "base"),
    [(None, "1395.00"), ("160", "1395.00"), ("159", None)],
    ids=["counted", "stated", "fewer"],
)
def test_the_minimum_of_february(stated: str | None, base: str | None) -> None:
    """24 days with the hours of the calendar, undetermined with fewer."""
    hours = None if stated is None else ContributableHours(Decimal(stated))
    result = month("B4", 2, facts=PeriodFacts(ordinary_hours_worked=hours))
    (told,) = [d for d in result.decisions if d.capability == "inps_employee"]
    blocked = [
        i.code
        for i in result.issues
        if i.blocks and i.code.startswith("inps_minimum_base")
    ]

    if base is None:
        assert blocked == ["inps_minimum_base_undetermined"]
        return
    assert told.inputs["base"] == Decimal(base)
    assert blocked == []
