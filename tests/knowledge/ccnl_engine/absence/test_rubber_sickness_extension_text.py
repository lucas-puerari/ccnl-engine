"""Signed 2025 renewal Art. 39 c. 8, PDF p. 33; signed base pp. 65-67.

At level I in January 2026 (EUR 1,614.73 monthly), half of one
1/26 daily quota is EUR 31.05. Disability adds 2, 3 or 4 months to
the 6, 9 or 12 ordinary comporto months. Certified therapy days are
excluded up to the ordinary comporto's length.
"""

from collections.abc import Mapping
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.sickness.integration.models import SicknessRules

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
        assert [disability.extra_days(m, date(2026, 1, 1)) for m in (0, 36, 72)] == [
            61,
            91,
            122,
        ]
        assert sick.excluded_treatment_days
        assert sick.cumulation.therapy_cap_share == Decimal(1)
    assert Decimal("1614.73") / 26 / 2 > Decimal("31.04")
    assert Decimal("1614.73") / 26 / 2 < Decimal("31.06")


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
