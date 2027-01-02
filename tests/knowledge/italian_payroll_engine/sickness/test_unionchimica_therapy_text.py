"""Unionchimica art. 45: the renewal of 2023 (p. 11) excludes therapy from comporto.

The 2009 text (art. 45 B, p. 209) pays 65 + 65 + 85 = 215 working days for
this level D clerk. We apply the more favourable reading: the five therapy days
do not use up paid days either. 8 May 2025 through 13 March 2026 has 222
weekdays less seven holidays (2 June, 15 August, 8/25/26 December, 1/6 January):
215 days before the exclusion, 210 after. 16-20 March therefore falls on days
211-215 at 50%: 5 x 2,267.00 / 25 x 1/2 = 226.70. Day 216 is unpaid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_therapy_days_preserve_comporto_and_paid_days() -> None:
    """The same five days are unpaid without the certified therapy exclusion."""
    again = SicknessEpisode(
        "again", date(2026, 3, 16), date(2026, 3, 20), hospital_stays=()
    )
    past = SicknessEpisode(
        "past", date(2026, 3, 23), date(2026, 3, 23), hospital_stays=()
    )
    for therapy, waiting, integration in ((False, "0", "0"), (True, "136.02", "90.68")):
        history = SicknessEpisode(
            "long",
            date(2025, 5, 8),
            date(2026, 3, 13),
            hospital_stays=(),
            excluded_comporto_days=tuple(date(2026, 3, day) for day in range(9, 14))
            if therapy
            else (),
        )
        result = run(
            3,
            again,
            past,
            earlier=(history,),
            hired=date(2025, 1, 1),
            probation_until=date(2025, 4, 1),
            ccnl="chimica-affini-pmi-unionchimica",
            level="D",
            category=IMPIEGATO,
        )
        assert paid(result, "_abs") == Decimal("544.08")
        assert paid(result, "_crnz") == Decimal(waiting)
        assert paid(result, "_intg") == Decimal(integration)
        assert paid(result, "_inps") == 0
