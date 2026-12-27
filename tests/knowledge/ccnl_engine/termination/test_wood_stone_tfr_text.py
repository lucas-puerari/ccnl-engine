"""2014 signed CCNL arts. 87 and 92, PDF pp. 69 and 71-72.

Each pays one thirteenth-and-a-half of the continuing pay in the year;
wood manual workers hired after 1990 take all 30/30 of that base, not an
older reduced fraction. A wood D hire of 1 January 2026 leaving 31 March
has March base EUR 1,639.71 plus three twelfths of the thirteenth, EUR
409.93, yielding EUR 2,049.64 / 13.5 = EUR 151.83 before the statutory
0.5% additional IVS deduction. Earlier cohorts are not covered here.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.termination.builders import Leaver, terminate

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    "category",
    [WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO],
    ids=["office", "manual"],
)
def test_wood_tfr_includes_the_earned_thirteenth_at_full_rate(
    category: WorkerCategory,
) -> None:
    """The art. 92 30/30 rate equals the art. 87 base for post-1990 hires."""
    result = terminate(
        Leaver(_ID, "D", date(2026, 1, 1), category, subsector="legno"),
        date(2026, 3, 31),
    )
    (tfr,) = (item for item in result.decisions if item.capability == "tfr")
    assert tfr.inputs["base"] == Decimal("2049.64")
    assert tfr.inputs["quota"] == Decimal("151.83")
