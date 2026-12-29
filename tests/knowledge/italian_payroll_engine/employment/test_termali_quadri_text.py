"""Aziende termali (CCNL of 8 October 2024): the quadri of the 1° Super.

Art. 15, Quadri, II (PDF p. 31): "Al quadro si applicano il trattamento
economico di cui ai parametri A) o B) del livello 1° Super e la normativa
contrattuale prevista per gli impiegati"; nota a verbale, I a): "qualifica di
quadro: declaratoria del livello 1° Super e relativi profili tassativi".

March 2026 (arts. 82 and 83, p. 69), four increments of 18.07 (art. 36, p.
46): 1SA 1,980.48 + 531.96 + 10.32 + 72.28 = 2,595.04, 1SB 1,856.59 + 531.38 +
10.32 + 72.28 = 2,470.57.  Art. 24 at 1SA, column "Impiegati": the hour is
2,595.04 / 173.33 = 14.9717, the quota of the percentages, without the EDR,
2,584.72 / 173.33 = 14.9121:

- two hours of overtime: 29.9434 + 14.9121 x 2 x 0.40 = 41.87;
- four hours of ordinary night: 14.9121 x 4 x 0.50 = 29.82.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("aziende-termali-federterme")

_CCNL = "aziende-termali-federterme"
_DAY = date(2026, 3, 10)
_QUADRO = WorkerCategory.QUADRO


@pytest.mark.parametrize("category", [_QUADRO, None], ids=["stated", "level"])
@pytest.mark.parametrize(("level", "gross"), [("1SA", "2595.04"), ("1SB", "2470.57")])
def test_the_two_parameters_are_of_the_quadri(
    level: str, gross: str, category: WorkerCategory | None
) -> None:
    """The level fixes the category, and the pay is the one of the tables."""
    result = march_run(_CCNL, level, category)

    assert result.period_gross == Decimal(gross)
    assert load_ccnl(_CCNL).level_by_code(level).category is _QUADRO


def test_an_impiegato_is_of_the_first_level() -> None:
    """Nota a verbale, I b): the impiegati start from the 1° level."""
    with pytest.raises(InvalidInputError) as refused:
        march_run(_CCNL, "1SA", WorkerCategory.IMPIEGATO)

    assert str(refused.value) == (
        "category 'impiegato' is not admitted by level '1SA' of "
        "aziende-termali-federterme, which is reserved to category 'quadro': "
        "state 'quadro', or a level of 'impiegato' (5, 4, 3, 2, 1)"
    )


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(OvertimeEvent(_DAY, Decimal(2)), "41.87", id="overtime"),
        pytest.param(NightShiftEvent(_DAY, hours=Decimal(4)), "29.82", id="night"),
    ],
)
def test_the_premiums_of_the_impiegati(
    event: OvertimeEvent | NightShiftEvent, amount: str
) -> None:
    """A quadro has the column "Impiegati" of art. 24."""
    result = march_run(_CCNL, "1SA", _QUADRO, event)

    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal(amount)]
