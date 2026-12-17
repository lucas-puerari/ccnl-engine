"""Commercio, operatori di vendita: protocol art. 12 (2026 text, PDF pp. 496-497).

"a) Fino a 6 anni 8 5 3 / b) Oltre 6 anni 12 8 4": months of comporto, of
full and of half pay, reached "in complesso, durante 12 mesi consecutivi"
(a) or "18 mesi consecutivi" (b), "anche in caso di diverse malattie".
Months as calendar days (5 = 152, 8 = 243, 12 = 365): a ten-day illness
in March 2026 is paid in full when fresh; after 150 days of sickness in
the twelve months before it, from the third day it is paid at half; a
worker past six years still has full pay, the band of 243 days over 18
months.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Permanent
from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment
from ccnl_engine.sickness.cumulation.worker import SicknessWorker
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.sickness.variant.rules import with_sickness_variant

_CCNL = with_sickness_variant(
    load_ccnl("commercio-confcommercio"), WorkerCategory.IMPIEGATO, Permanent(), "OV1"
)
_EPISODE = SicknessEpisode("current", date(2026, 3, 2), date(2026, 3, 11))
_PAST = SicknessEpisode("past", date(2025, 6, 1), date(2025, 10, 28))


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "earlier", "rates"),
    [
        (date(2022, 1, 1), (), [Decimal(1)] * 10),
        (date(2022, 1, 1), (_PAST,), [Decimal(1)] * 2 + [Decimal("0.5")] * 8),
        (date(2015, 1, 1), (_PAST,), [Decimal(1)] * 10),
    ],
    ids=["fresh", "after_150_days", "over_six_years"],
)
def test_the_pay_of_art_12(
    hired: date, earlier: tuple[SicknessEpisode, ...], rates: list[Decimal]
) -> None:
    """Rate of each day of the March illness."""
    work = _CCNL.work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    worker = SicknessWorker(
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    )
    treatment = CumulativeTreatment(rules, rules.cumulation, _EPISODE, earlier, worker)

    assert [treatment.day(i, date(2026, 3, 1 + i)).rate for i in range(1, 11)] == rates
