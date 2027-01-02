"""Studi professionali art. 124 (p. 67): a holiday in a sickness reaches 100%.

"per le festivita' cadenti nel periodo di malattia o infortunio, il lavoratore
ha diritto ad una indennita' integrativa [...] in modo da raggiungere
complessivamente il 100%".  Level 4 hired in 2026, 1,595.42, sick from Monday 25 May to
Friday 5 June 2026: June pays five days of it at 1/26, 306.81; INPS pays 50%,
153.41, and the CCNL 75% to the twentieth day (art. 117), 76.70 of top-up.
2 June reaches 100%, 25% of 61.36 more, 15.34: 92.04.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("studi-professionali-confprofessioni")
def test_the_holiday_of_a_sickness_is_paid_whole() -> None:
    """The top-up of June holds the 15.34 of 2 June."""
    result = commercio_run(
        SicknessEpisode("s", date(2026, 5, 25), date(2026, 6, 5)),
        month=6,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )

    (top_up,) = (i.amount for i in result.pay_items if i.item_id.endswith("_intg"))
    assert top_up == Decimal("92.04")
