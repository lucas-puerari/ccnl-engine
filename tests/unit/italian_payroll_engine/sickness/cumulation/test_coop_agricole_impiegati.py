"""Cooperative agricole impiegati and quadri, art. 50 a) (PDF pp. 98-99).

Full monthly salary for 3, 5 or 6 months and half salary for as many, by
seniority under 5 years, 5 to 10, over 10; the sick periods of the 12
months are summed for the pay; the job is kept 12 months in 18.  Months
at 365/12: 3=91, 6=183, 10=304, 12=365.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_START = date(2026, 1, 1)


def _rules(category: WorkerCategory = WorkerCategory.IMPIEGATO) -> SicknessRules:
    work = load_ccnl("cooperative-consorzi-agricoli").work_rules
    assert work is not None
    return work.sickness_rules_by_category[category]


def _treatment(
    seniority: int,
    *earlier: SicknessEpisode,
    start: date = _START,
    days: int = 500,
) -> CumulativeTreatment:
    rules = _rules()
    assert rules.cumulation is not None
    worker = SicknessWorker(
        seniority=SeniorityFact(seniority, start, SenioritySource.PAYSLIP)
    )
    episode = SicknessEpisode("e", start, start + timedelta(days=days - 1))
    return CumulativeTreatment(rules, rules.cumulation, episode, earlier, worker)


def _day(
    treatment: CumulativeTreatment, nth: int, start: date = _START
) -> tuple[bool, Decimal]:
    result = treatment.day(nth, start + timedelta(days=nth - 1))
    return result.beyond_comporto, result.rate


def test_the_bundle_rule_of_the_impiegati() -> None:
    """Salary from the first day, no per-episode comporto, quadri alike."""
    rules = _rules()
    assert rules.carenza_integration_rate == Decimal(1)
    assert rules.full_pay_integration_rate == Decimal(1)
    assert rules.cumulation is not None
    assert rules.cumulation.reset_after_days is None
    assert rules.cumulation.reduced_integration_rate == Decimal(0)
    assert not rules.reference_wage_base
    assert rules.inps_regime is None
    assert _rules(WorkerCategory.QUADRO).cumulation == rules.cumulation
    work = load_ccnl("cooperative-consorzi-agricoli").work_rules
    assert work is not None
    assert WorkerCategory.DIRIGENTE not in work.sickness_rules_by_category


@pytest.mark.census("cooperative-consorzi-agricoli")
@pytest.mark.parametrize(
    ("start", "full", "half_until"),
    [(0, 91, 184), (60, 152, 305), (120, 183, 366)],
)
def test_the_bands(start: int, full: int, half_until: int) -> None:
    """3, 5, 6 months in full and as many at half, 12 months in 18."""
    rules = _rules()
    assert rules.cumulation is not None
    band = rules.cumulation.band_of(start)
    assert band.seniority_months_from == start
    assert band.full_pay_days == full
    assert band.comporto_days == 365
    assert band.window_months == 18
    assert band.pay_window_months == 12
    assert [(s.day_from, s.day_until, s.integration_rate) for s in band.steps] == [
        (full + 1, half_until, Decimal("0.50"))
    ]


@pytest.mark.parametrize(
    ("seniority", "nth", "beyond", "rate"),
    [
        # 3 years: 91 days in full, 92 at half, unpaid to the comporto.
        (36, 1, False, "1"),
        (36, 91, False, "1"),
        (36, 92, False, "0.50"),
        (36, 183, False, "0.50"),
        (36, 184, False, "0"),
        (36, 365, False, "0"),
        (36, 366, True, "0"),
        # 7 years: 152 in full, half to day 304.
        (84, 152, False, "1"),
        (84, 153, False, "0.50"),
        (84, 304, False, "0.50"),
        (84, 305, False, "0"),
        # 12 years: 183 in full, half to day 365, the whole comporto.
        (144, 183, False, "1"),
        (144, 184, False, "0.50"),
        (144, 365, False, "0.50"),
        (144, 366, True, "0"),
        # 59 months is under 5 years, 120 is the top band (worker-favourable).
        (59, 92, False, "0.50"),
        (60, 92, False, "1"),
        (119, 153, False, "0.50"),
        (120, 153, False, "1"),
    ],
)
def test_one_long_illness(seniority: int, nth: int, beyond: bool, rate: str) -> None:
    """A long illness crosses the full and half pay and the comporto."""
    got_beyond, got_rate = _day(_treatment(seniority), nth)
    assert got_beyond is beyond
    if not beyond:
        assert got_rate == Decimal(rate)


def test_the_full_pay_ends_after_91_days_of_the_12_months() -> None:
    """60 earlier days of the 12 months: the new illness has 31 in full.

    Earlier illness 2025-09-01 to 2025-10-30 (60 days), a new one from
    2026-03-01: day 31 (2026-03-31) is the 91st of the 12 months.
    """
    earlier = SicknessEpisode("a", date(2025, 9, 1), date(2025, 10, 30))
    start = date(2026, 3, 1)
    treatment = _treatment(36, earlier, start=start, days=60)
    assert treatment.chain_days(start) == 61
    assert _day(treatment, 31, start) == (False, Decimal(1))
    assert _day(treatment, 32, start) == (False, Decimal("0.50"))
    assert treatment.first_reduced() == date(2026, 4, 1)


def test_an_illness_older_than_12_months_counts_for_the_job_only() -> None:
    """13 to 16 months back: out of the pay count, in the comporto of 18.

    Earlier illness 2024-11-01 to 2024-12-30 (60 days), a new one from
    2026-03-01: the 12 months start on 2025-03-02, the 18 on 2024-09-02.
    """
    earlier = SicknessEpisode("a", date(2024, 11, 1), date(2024, 12, 30))
    start = date(2026, 3, 1)
    treatment = _treatment(36, earlier, start=start, days=100)
    assert treatment.chain_days(start) == 1
    assert treatment.comporto_count(start) == 61
    assert _day(treatment, 91, start) == (False, Decimal(1))
    assert treatment.first_reduced() == start + timedelta(days=91)


def test_the_comporto_sums_the_illnesses_of_18_months() -> None:
    """300 earlier days in the 18 months: the job is kept 65 days more.

    Earlier illness 2025-01-01 to 2025-10-27 (300 days), a new one from
    2026-03-01; the 18 months end on 2026-05-04 start on 2024-11-05 and hold
    the whole earlier illness: day 65 is the 365th, day 66 past it.
    """
    earlier = SicknessEpisode("a", date(2025, 1, 1), date(2025, 10, 27))
    start = date(2026, 3, 1)
    treatment = _treatment(144, earlier, start=start, days=100)
    assert _day(treatment, 65, start)[0] is False
    assert _day(treatment, 66, start)[0] is True
