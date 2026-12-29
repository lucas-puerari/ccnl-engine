"""Sistemazioni idraulico-forestali, impiegati: the level gives the category.

Art. 35: "Gli impiegati forestali si classificano in sei livelli"; art. 36:
the quadri are "nell'ambito del predetto livello degli impiegati", the sixth
(level I6Q).  Art. 37 has one column of premiums: 50% at night and on a
holiday.  Four hours of night at level I1 are 1,414.57 / 169 x 4 x 50% = 16.74;
at I6 and I6Q (2,018.65 + 132.20) / 169 x 4 x 50% = 25.45, as art. 39
c. 3 does not list the indennità di funzione among the elements of the hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

_ID = "sistemazioni-idraulico-forestali-impiegati"
_NIGHT = NightShiftEvent(date(2026, 3, 10), hours=Decimal(4))


def test_the_levels_hold_impiegati_and_the_quadri_of_the_sixth() -> None:
    """Six levels of impiegati; the quadri have level I6Q."""
    held = {level.code: level.category for level in load_ccnl(_ID).levels}

    assert held.pop("I6Q") is WorkerCategory.QUADRO
    assert set(held) == {"I1", "I2", "I3", "I4", "I5", "I6"}
    assert set(held.values()) == {WorkerCategory.IMPIEGATO}


@pytest.mark.parametrize(
    ("level", "premium", "cost"),
    [
        ("I1", "16.74", "1979.38"),
        ("I6", "25.45", "2882.45"),
        ("I6Q", "25.45", "3018.96"),
    ],
)
def test_the_category_is_not_asked(level: str, premium: str, cost: str) -> None:
    """The premium and the INPS rates of the category the level holds."""
    result = march_run(_ID, level, None, _NIGHT)

    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal(premium)
    ]
    assert result.period_employer_cost == Decimal(cost)
    assert "category" not in {i.fact for i in result.issues}
    assert "employer_rate_category_assumed" not in {i.code for i in result.issues}


def test_an_operaio_has_a_ccnl_file_of_his_own() -> None:
    """The operai are in art. 49, not in these levels."""
    with pytest.raises(InvalidInputError, match="not admitted by level 'I1'"):
        march_run(_ID, "I1", WorkerCategory.OPERAIO)
