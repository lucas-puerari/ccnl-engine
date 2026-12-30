"""A sickness band 'oltre N anni' starts at 12 x N completed months.

Someone recognised from 1 January 2021 has worked five whole years on 31
December 2025: 1 January 2026 is the first day over them, and the completed
months are 60.  A band from the 61st would come a month late.

Ten days of one illness from 1 January 2026, 100.00 a day, one month short
of the threshold and at it:

- UNASCA art. 23, "superiore a 5 anni": days 91-100, half then whole,
  500.00 and 1,000.00;
- Unionalimentari art. 36, "fino a 5 anni compiuti", "oltre 5 anni": days
  181-190, past the 180 days then half, 0 and 500.00;
- ANCE impiegati art. 66, "fino a due anni compiuti", "da oltre due anni e
  fino a sei anni compiuti", "superiore a sei anni compiuti": days 181-190,
  0 and 500.00 at two years, 500.00 and 750.00 at six; the same clause of
  the artigiani, the cooperative and the PMI counts 183 days;
- minerarie art. 40, "fino a 3 anni", "fino a 6 anni", "oltre 6 anni": days
  91-100 at three years and 121-130 at six, 500.00 and 1,000.00;
- ABI art. 66, "da oltre 5 anni e fino a 10 anni" to "oltre i 25 anni": the
  ten days past 6, 8, 12, 15 and 18 months, 0 and 1,000.00;
- the CCNLs "da 5 a 10 anni", "oltre i 10 anni" (tabacco, contoterzismo,
  impiegati agricoli): the ten days past the fifth month (150 or 152 days),
  500.00 and 1,000.00;
- metalmeccanico artigianato art. 73, impiegati, "oltre i 5 anni compiuti":
  days 61-70, 500.00 and 1,000.00;
- vetro art. 52, "oltre 3 anni e fino a 6 anni compiuti", "oltre 6 anni":
  days 106-115 at three years and 151-160 at six, 700.00 and 1,000.00.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import Permanent, SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.counting.rules import with_window_counting
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

_START = date(2026, 1, 1)
_DAILY = Decimal(100)
_IMPIEGATO = WorkerCategory.IMPIEGATO
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)


def _ten_days(
    slug: str,
    category: WorkerCategory | None,
    seniority: SeniorityFact,
    first: int,
    *,
    window: bool = False,
) -> Decimal:
    """Pay ten days of one illness, INPS paying nothing.

    Returns:
        The gross pay of the ten days from day ``first`` of the illness.
    """
    ccnl = with_window_counting(load_ccnl(slug), window)
    work = with_sickness_variant(ccnl, category, Permanent()).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    pay = SickPayRules(
        inps=_INPS,
        inps_cover=False,
        ccnl=work.sickness_rules,
        worker=SicknessWorker(seniority=seniority),
    )
    episode = SicknessEpisode("a", _START, _START + timedelta(days=729))
    span = (
        _START + timedelta(days=first - 1),
        _START + timedelta(days=first + 8),
    )
    segments = classify_days(episode, span, SicknessHistory(), pay)
    assert sum((s.last - s.first).days + 1 for s in segments) == 10
    return sum(
        (s.worker_rate * _DAILY * ((s.last - s.first).days + 1) for s in segments),
        Decimal(0),
    )


def _months(months: int) -> SeniorityFact:
    return SeniorityFact(months, _START, SenioritySource.EMPLOYER_RECORDS)


@pytest.mark.parametrize(
    ("slug", "category", "threshold", "first", "short", "reached"),
    [
        ("autoscuole-unasca", None, 60, 91, 500, 1000),
        ("alimentari-pmi-unionalimentari", None, 60, 181, 0, 500),
        ("edilizia-ance-impiegati", None, 24, 181, 0, 500),
        ("edilizia-ance-impiegati", None, 72, 181, 500, 750),
        ("edilizia-artigianato-cna", _IMPIEGATO, 24, 184, 0, 500),
        ("edilizia-artigianato-cna", _IMPIEGATO, 72, 184, 500, 750),
        ("edilizia-cooperative-ancpl", _IMPIEGATO, 24, 184, 0, 500),
        ("edilizia-cooperative-ancpl", _IMPIEGATO, 72, 184, 500, 750),
        ("edilizia-pmi-confapi-aniem", _IMPIEGATO, 24, 184, 0, 500),
        ("edilizia-pmi-confapi-aniem", _IMPIEGATO, 72, 184, 500, 750),
        ("attivita-minerarie-assorisorse", None, 36, 91, 500, 1000),
        ("attivita-minerarie-assorisorse", None, 72, 121, 500, 1000),
        ("bancari-abi", None, 60, 181, 0, 1000),
        ("bancari-abi", None, 120, 241, 0, 1000),
        ("bancari-abi", None, 180, 361, 0, 1000),
        ("bancari-abi", None, 240, 451, 0, 1000),
        ("bancari-abi", None, 300, 541, 0, 1000),
        ("tabacco-apti", _IMPIEGATO, 120, 151, 500, 1000),
        ("contoterzismo-caiagromec", _IMPIEGATO, 120, 153, 500, 1000),
        ("impiegati-tecnici-agricoli", None, 120, 151, 500, 1000),
        ("metalmeccanico-artigianato", _IMPIEGATO, 60, 61, 500, 1000),
        ("vetro-meccanizzato-assovetro", _IMPIEGATO, 36, 106, 700, 1000),
        ("vetro-meccanizzato-assovetro", _IMPIEGATO, 72, 151, 700, 1000),
    ],
)
def test_the_band_starts_when_the_years_are_complete(
    slug: str,
    category: WorkerCategory | None,
    threshold: int,
    first: int,
    short: int,
    reached: int,
) -> None:
    """One month short of the years, then the years complete."""
    assert _ten_days(slug, category, _months(threshold - 1), first) == short
    assert _ten_days(slug, category, _months(threshold), first) == reached


@pytest.mark.parametrize(
    ("recognised_from", "expected"),
    [(date(2021, 1, 1), 1000), (date(2021, 1, 2), 500)],
    ids=["five_years_and_a_day", "five_years"],
)
def test_the_day_over_five_years(recognised_from: date, expected: int) -> None:
    """On 1 January 2026 the first has 5 years and a day, the second 5 years."""
    seniority = SeniorityFact.since(recognised_from, SenioritySource.EMPLOYER_RECORDS)

    assert _ten_days("autoscuole-unasca", None, seniority, 91) == expected


@pytest.mark.parametrize(
    ("threshold", "first"), [(60, 241), (120, 301), (180, 421), (240, 541), (300, 661)]
)
def test_the_48_months_of_abi_start_at_the_same_years(
    threshold: int, first: int
) -> None:
    """Art. 66 c. 2: past 8, 10, 14, 18 and 22 months the next band still pays.

    Short of the years the job is no longer kept and the last period has the
    legal minimum of its first 90 or 180 days, over by then: 0, then 1,000.00.
    """
    short = _ten_days("bancari-abi", None, _months(threshold - 1), first, window=True)
    reached = _ten_days("bancari-abi", None, _months(threshold), first, window=True)

    assert (short, reached) == (Decimal(0), Decimal(1000))
