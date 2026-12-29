"""Signed 2025 renewal Art. 39 c. 8, PDF p. 33; signed base pp. 65-67.

At level I in January 2026 (EUR 1,614.73 monthly), half of one
1/26 daily quota is EUR 31.05. Disability adds 2, 3 or 4 months to
the 6, 9 or 12 ordinary comporto months. Certified therapy days are
excluded up to the ordinary comporto's length.
"""

from collections.abc import Mapping
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def _sickness() -> tuple[SicknessRules, Mapping[WorkerCategory, SicknessRules]]:
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    sick = work.sickness_rules
    assert sick is not None
    return sick, work.sickness_rules_by_category


def test_disability_and_certified_lifesaving_therapy() -> None:
    """Art. 39 c. 8, 2025 PDF p. 33: 8/12/16 months, therapy cap 100%."""
    ordinary, categories = _sickness()
    for sick in (ordinary, *categories.values()):
        assert sick.cumulation is not None
        bands = sick.cumulation.bands
        assert [b.comporto_days for b in bands] == [183, 274, 365]
        disability = sick.cumulation.disability
        assert disability is not None
        assert [disability.extra_days(m, date(2026, 1, 1)) for m in (0, 37, 73)] == [
            61,
            91,
            122,
        ]
        assert sick.excluded_treatment_days
        assert sick.cumulation.therapy_cap_share == Decimal(1)
    assert Decimal("1614.73") / 26 / 2 > Decimal("31.04")
    assert Decimal("1614.73") / 26 / 2 < Decimal("31.06")


def test_strict_three_and_six_year_anniversaries() -> None:
    """2020 Art. 39 c. 8, pp. 65-66: 'fino a 3 anni', 'oltre 3 e fino a 6'.

    At the anniversary the lower band still applies. Level D January
    2026 minimum EUR 2,162.08: the group 1 day 92 differs by EUR 27.72
    between 2/3 and full pay, before statutory adjustments.
    """
    ordinary, categories = _sickness()
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    for anniversary, lower, upper in (
        (date(2026, 1, 1), 0, 37),
        (date(2029, 1, 1), 37, 73),
    ):
        day_before = anniversary - timedelta(days=1)
        assert day_before < anniversary
        at = 36 if lower == 0 else 72
        for sick in (ordinary, *categories.values()):
            assert sick.cumulation is not None
            assert sick.cumulation.band_of(at).seniority_months_from == lower
            assert sick.cumulation.band_of(upper).seniority_months_from == upper
            assert sick.cumulation.disability is not None
            assert sick.cumulation.disability.extra_days(at, anniversary) in {61, 91}
        selected = injury.for_worker(apprentice=False, seniority_months=at)
        assert selected.integration_bands[1].month_from == (3 if lower == 0 else 4)
    day = Decimal("2162.08") / 26
    assert (day / 3).quantize(Decimal("0.01")) == Decimal("27.72")


def test_groups_one_two_full_then_two_thirds_then_half() -> None:
    """Base Art. 39 c. 9, PDF p. 66: three, four, five full months.

    At level I the first reduced day is two thirds of EUR 1,614.73/26,
    or EUR 41.40; the subsequent half-pay day is EUR 31.05.
    """
    _, categories = _sickness()
    assert categories
    for category, sick in categories.items():
        assert category != WorkerCategory.OPERAIO
        assert sick.cumulation is not None
        assert [b.full_pay_days for b in sick.cumulation.bands] == [91, 122, 152]
        assert sick.cumulation.reduced_integration_rate == Decimal("0.5")
        assert not sick.cumulation.reduced_uncovered_only
        assert [b.steps[0].integration_rate for b in sick.cumulation.bands] == [
            Decimal("0.6667")
        ] * 3
    # Art. 39 c. 9 b-c, p. 66: "sempreché non risultino superati i
    # limiti temporali"; otherwise "metà quando non risulti applicabile".
    # An industry clerk without INPS sickness pay cannot exceed its time limit.
    for sick in categories.values():
        assert sick.provenance is not None
        assert sick.provenance.transformation is not None
        assert "DECLARED READING: industry impiegati and quadri" in (
            sick.provenance.transformation
        )
    d_day = Decimal("2162.08") / 26
    assert (d_day * 2 / 3).quantize(Decimal("0.01")) == Decimal("55.44")
    assert (d_day / 2).quantize(Decimal("0.01")) == Decimal("41.58")
    daily = Decimal("1614.73") / 26
    assert (daily * 2 / 3).quantize(Decimal("0.01")) == Decimal("41.40")
    assert (daily / 2).quantize(Decimal("0.01")) == Decimal("31.05")


def test_group_three_uncovered_only_half_pay() -> None:
    """Art. 39 c. 9, base PDF p. 65: half only after INPS stops."""
    ordinary, _ = _sickness()
    assert ordinary.cumulation is not None
    assert ordinary.cumulation.reduced_uncovered_only
    assert ordinary.cumulation.reduced_integration_rate == Decimal("0.5")
    assert [b.full_pay_days for b in ordinary.cumulation.bands] == [91, 122, 152]
