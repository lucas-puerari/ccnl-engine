"""Annex G pp. 216-217 and renewed art. 62 D p. 21: sickness in CIG.

Level 3 monthly EUR 1,853.17 gives three ordinary sick waiting days of
3 * 1,853.17 / 26 = EUR 213.83. Only when the worker's entire unit or
group is suspended at zero hours and INPS pays CIG is the top-up EUR 0.
In all other cases ordinary sickness continues: planned work stays whole,
while planned CIG hours are capped at stated net CIG coverage. EUR 100 net
is EUR 100 / (1 - 0.0949) = EUR 110.49 gross (9.49% worker contributions).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("category", "net", "waiting"),
    [
        (WorkerCategory.OPERAIO, "0", "0"),
        (WorkerCategory.IMPIEGATO, "0", "0"),
        (WorkerCategory.OPERAIO, "100", "110.49"),
        (WorkerCategory.IMPIEGATO, "100", "110.49"),
    ],
    ids=[
        "operaio-suspended",
        "impiegato-suspended",
        "operaio-reduced",
        "impiegato-reduced",
    ],
)
def test_sick_pay_cannot_exceed_wage_guarantee(
    category: WorkerCategory, net: str, waiting: str
) -> None:
    """Zero means whole-unit zero-hour CIG; other coverage is caller-stated."""
    result = commercio_run(
        SicknessEpisode(
            "s",
            date(2026, 3, 9),
            date(2026, 3, 11),
            wage_guarantee_net=Decimal(net),
        ),
        month=3,
        ccnl_id="tessile-smi",
        level_code="3",
        category=category,
    )
    paid = sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_crnz")),
        Decimal(0),
    )
    assert paid == Decimal(waiting)
