"""Art. 62 D, renewal p. 21: sickness when wage guarantee interrupts work.

The 2026 level 3 earns EUR 1,853.17 monthly; three sick days cost
3 * 1,853.17 / 26 = EUR 213.83 without the CIG cap. When the insurer
pays wage guarantee instead of sickness indemnity, its employer top-up is
zero. On reduced hours, EUR 100 net is EUR 100 / (1 - 0.0949) =
EUR 110.49 of gross employer pay (worker contribution rate 9.49%).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.inputs import WorkerCategory
from ccnl_engine.sickness.models import SicknessEpisode
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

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
    """The signed net CIG ceiling is caller-stated, not inferred from hours."""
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
