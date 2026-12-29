"""Unionchimica art. 45, renewal of 25 July 2013: the sickness pay starts anew.

PDF p. 7, for the Chimica - Concia: "Il trattamento economico suindicato
ricomincia ex novo in caso di malattia e infortunio dopo un periodo di 4 mesi
senza assenza per malattia o infortunio non sul lavoro o comunque dopo 12 mesi
dal giorno in cui è cessato il diritto al trattamento economico al 100%".

An impiegato of level D, 2,267.00 a month, less than six years of service: 65
working days in full.  Ill from Monday 5 January to Friday 10 April 2026, 14
weeks less Epiphany and Easter Monday, 68 working days.  Eleven days from Monday
to Saturday are 11 x 2,267.00 / 25 = 997.48.

- Ill again on 3-14 August, 114 days after: 2/3, 997.48 x 0.6667 = 665.02.
- Ill again on 7-18 September, 149 days after: the whole 997.48.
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

_WINTER = SicknessEpisode(
    "winter", date(2026, 1, 5), date(2026, 4, 10), hospital_stays=()
)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("month", "first", "last", "firm"),
    [(8, 3, 14, "665.02"), (9, 7, 18, "997.48")],
    ids=["within-four-months", "after-four-months"],
)
def test_the_full_pay_starts_anew_after_four_months(
    month: int, first: int, last: int, firm: str
) -> None:
    """The 69th working day is at 2/3, unless four months passed."""
    again = SicknessEpisode(
        "again", date(2026, month, first), date(2026, month, last), hospital_stays=()
    )
    result = run(
        month,
        again,
        earlier=(_WINTER,),
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        hired=date(2025, 1, 1),
        category=IMPIEGATO,
    )

    assert paid(result, "_abs") == Decimal("997.48")
    assert paid(result, "_crnz") + paid(result, "_intg") == Decimal(firm)
