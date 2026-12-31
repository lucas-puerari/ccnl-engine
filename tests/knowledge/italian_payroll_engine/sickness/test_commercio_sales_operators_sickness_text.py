"""Commercio, operatori di vendita: protocol art. 12 (2026 text, PDF pp. 498-499).

"a) Fino a 6 anni 8 5 3 / b) Oltre 6 anni 12 8 4": months of comporto, of
full and of half pay, reached "in complesso, durante 12 mesi consecutivi"
(a) or "18 mesi consecutivi" (b), "anche in caso di diverse malattie".
A single illness runs by calendar months: from 1 February 2026 five months
are 150 days (to 30 June), eight 242 (to 30 September), twelve 365.  Several
add up in days (5 = 152, 8 = 243, 12 = 365): one sick day on 10 December 2025
leaves 151 days of full pay and 242 of comporto.  When February is its
relapse, the months run from 10 December: five are 151 days, eight 243, one
of them used, so 150 and 242.

In days: a ten-day illness
in March 2026 is paid in full when fresh; after 150 days of sickness in
the twelve months before it, from the third day it is paid at half; a
worker past six years still has full pay, the band of 243 days over 18
months.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

_CCNL = with_sickness_variant(
    load_ccnl("commercio-confcommercio"), WorkerCategory.IMPIEGATO, Permanent(), "OV1"
)
_EPISODE = SicknessEpisode("current", date(2026, 3, 2), date(2026, 3, 11))
_PAST = SicknessEpisode("past", date(2025, 6, 1), date(2025, 10, 28))


def _treatment(
    hired: date, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...]
) -> CumulativeTreatment:
    work = _CCNL.work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    worker = SicknessWorker(
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    )
    return CumulativeTreatment(rules, rules.cumulation, episode, earlier, worker)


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
    treatment = _treatment(hired, _EPISODE, earlier)

    assert [treatment.day(i, date(2026, 3, 1 + i)).rate for i in range(1, 11)] == rates


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "december", "full", "comporto"),
    [
        (date(2022, 1, 1), None, 150, 242),
        (date(2015, 1, 1), None, 242, 365),
        (date(2022, 1, 1), "another", 151, 242),
        (date(2022, 1, 1), "the same", 150, 242),
    ],
    ids=["one-illness", "over-six-years", "two-illnesses", "relapse"],
)
def test_the_months_of_an_illness_from_february(
    hired: date, december: str | None, full: int, comporto: int
) -> None:
    """Last day of full pay and of the job kept, half pay between them."""
    past = SicknessEpisode("december", date(2025, 12, 10), date(2025, 12, 10))
    episode = SicknessEpisode(
        "long",
        date(2026, 2, 1),
        date(2027, 3, 31),
        relapse_of="december" if december == "the same" else None,
    )
    treatment = _treatment(hired, episode, () if december is None else (past,))

    days = [
        treatment.day(n, date(2026, 1, 31) + timedelta(days=n))
        for n in (full, full + 1, comporto, comporto + 1)
    ]

    assert [d.rate for d in days[:3]] == [Decimal(1), Decimal("0.5"), Decimal("0.5")]
    assert [d.beyond_comporto for d in days] == [False, False, False, True]
