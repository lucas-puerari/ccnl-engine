"""The diaria average in the sickness and injury pay of a whole run.

The hand figures are those of the text test of protocol art. 12. The INAIL
day is 1,717.04 / 168 x 40 / 6 x 14 / 12 = 79.4926.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_agreed_diaria_illness_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent

pytestmark = pytest.mark.census("commercio-confcommercio")


@pytest.mark.parametrize(
    ("month", "event", "average", "paid"),
    [
        (3, text._WEEK, 1000, {"crnz": "255.81", "inps": "66.04", "intg": "104.50"}),
        (3, text._LONG, 3000, {"inps": "1144.58", "intg": "463.94"}),
        (1, text._INJURY, 1000, {"crnz": "170.54", "intg": "543.38"}),
        (3, text._INJURY, 1000, {"intg": "738.48"}),
        (7, text._INJURY, 4000, {"intg": "10.32"}),
    ],
)
def test_the_illness_holds_half_of_the_average(
    month: int,
    event: SicknessEpisode | WorkInjuryEvent,
    average: int,
    paid: dict[str, str],
) -> None:
    """January: 2,217.04 x 17 / 26 = 1,449.60 less 906.22 is 543.38.

    July, at half: 3,717.04 / 2 = 1,858.52 less 31 days at 75%, 1,848.20.
    """
    lines = text._lines(text._run(month, event, Decimal(average)))

    del lines["abs"]
    assert lines == {k: Decimal(v) for k, v in paid.items()}
