"""The diaria average in the sickness and injury pay of a whole run.

The hand figures are those of the text test of protocol art. 12.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.ccnl_engine.variable_pay import (
    test_commercio_agreed_diaria_illness_text as text,
)

if TYPE_CHECKING:
    from ccnl_engine.events import SicknessEpisode, WorkInjuryEvent

pytestmark = pytest.mark.census("commercio-confcommercio")


@pytest.mark.parametrize(
    ("month", "event", "average", "paid"),
    [
        (3, text._WEEK, 1000, {"crnz": "255.81", "inps": "66.04", "intg": "104.50"}),
        (3, text._LONG, 3000, {"inps": "1056.53", "intg": "551.99"}),
        (1, text._INJURY, 1000, {"crnz": "170.54", "intg": "672.84"}),
        (3, text._INJURY, 1000, {"intg": "949.70"}),
        (7, text._INJURY, 3000, {"intg": "24.35"}),
    ],
)
def test_the_illness_holds_half_of_the_average(
    month: int,
    event: SicknessEpisode | WorkInjuryEvent,
    average: int,
    paid: dict[str, str],
) -> None:
    """January, 17 days of top-up: 345.92 + 17 x 500 / 26 = 672.84."""
    lines = text._lines(text._run(month, event, Decimal(average)))

    del lines["abs"]
    assert lines == {k: Decimal(v) for k, v in paid.items()}
