"""Area comunicazione art. 27: the night, the holiday and the rest day worked.

Signed text of 2018, PDF p. 27: "lavoro notturno: 40%", "lavoro festivo: 45%",
"lavoro notturno festivo: 60%", "lavoro domenicale o festivo con riposo
compensativo: 10%".  Art. 64 (p. 54): "Nel caso di prestazione di lavoro spetterà
all'impiegato il pagamento delle ore lavorative effettivamente prestate con la
maggiorazione per lavoro festivo".

Level 4 in 2026: 1,808.56 / 173 = 10.4541, eight hours 83.63.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_K = HolidayWorkKind
_EIGHT = Decimal(8)
_MAY_DAY = date(2026, 5, 1)


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (NightShiftEvent(date(2026, 5, 5), hours=_EIGHT), ["33.45"]),
        (HolidayWorkEvent(_MAY_DAY, hours=_EIGHT), ["37.63", "83.63"]),
        (
            HolidayWorkEvent(date(2026, 5, 9), hours=_EIGHT, kind=_K.REST_DAY),
            ["37.63", "83.63"],
        ),
        (
            HolidayWorkEvent(_MAY_DAY, hours=_EIGHT, kind=_K.NIGHT_HOLIDAY),
            ["50.18", "83.63"],
        ),
        (
            HolidayWorkEvent(_MAY_DAY, hours=_EIGHT, kind=_K.HOLIDAY_COMPENSATORY_REST),
            ["8.36"],
        ),
        (
            HolidayWorkEvent(date(2026, 5, 10), hours=_EIGHT, kind=_K.SUNDAY),
            ["8.36"],
        ),
    ],
    ids=["night", "holiday", "rest-day", "night-holiday", "holiday-rest", "sunday"],
)
def test_eight_ordinary_hours(
    event: WorkEvent, paid: list[str], category: WorkerCategory
) -> None:
    """The premium, and the hours when no other day of rest is given."""
    result = artisan(event, month=5, category=category)

    assert amounts(result, "2026-05-regular_evt0") == [Decimal(x) for x in paid]
