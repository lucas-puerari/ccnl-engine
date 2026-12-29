"""2014 signed CCNL arts. 87 and 92, PDF pp. 69 and 71-72.

Each pays one thirteenth-and-a-half of the continuing pay in the year;
wood manual workers hired after 1990 take all 30/30 of that base, not an
older reduced fraction. A wood D hire of 1 January 2026 leaving 31 March
has March base EUR 1,639.71 plus three twelfths of the thirteenth, EUR
409.93, and on departure unused ferie EUR 125.65, ROL EUR 12.56 and
former-holiday permits EUR 25.13. These continuing earned-pay elements sum
to EUR 2,212.98 / 13.5 = EUR 163.92 before the statutory 0.5% additional
IVS deduction. Earlier cohorts are not covered here.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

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
    assert tfr.inputs["base"] == Decimal("2212.98")
    assert tfr.inputs["quota"] == Decimal("163.92")


def test_wood_manual_post_1990_full_thirtieths() -> None:
    """Art. 92 p. 72: 30/30 of EUR 2,212.98 / 13.5 = EUR 163.92."""
    result = terminate(
        Leaver(_ID, "D", date(2026, 1, 1), WorkerCategory.OPERAIO, subsector="legno"),
        date(2026, 3, 31),
    )
    (tfr,) = (item for item in result.decisions if item.capability == "tfr")
    assert tfr.inputs["quota"] == Decimal("163.92")


def test_stone_legacy_rule_does_not_change_2026_accrual() -> None:
    """Art. 100 p. 75 reserves pre-1990 balances, not a 2026 multiplier.

    Stone level 5: March EUR 1,718.71 + 3/12 of the thirteenth
    (EUR 429.68) + unused earned leave EUR 171.18 = EUR 2,319.57;
    / 13.5 = EUR 171.82.
    """
    result = terminate(
        Leaver(_ID, "5", date(2026, 1, 1), WorkerCategory.OPERAIO, subsector="lapidei"),
        date(2026, 3, 31),
    )
    (tfr,) = (item for item in result.decisions if item.capability == "tfr")
    assert tfr.inputs["quota"] == Decimal("171.82")
