"""ABI Art. 66 c. 3: the pay of R.D.L. 1825/1924 for the last illness.

With the 48-month counting the second example of the Chiarimento a verbale:
13 years of seniority, 14 months (420 days) of comporto, 13 (390 days)
already used.  The new illness keeps the job and the full pay for 30 days;
then the statute pays days 31 to 60 in full and 61 to 180 at half, and day
181 is past both.  With 4 years of seniority and 8 months (240 days), 7
(210) used: 30 days within the comporto, days 31 to 90 at half by the
statute (one month in full, two at half), day 91 past them.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.comporto.minimum.models import (
    LastPeriodMinimum,
    MinimumBand,
)
from italian_payroll_engine.sickness.counting.rules import with_window_counting
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay, SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.minimum.rules import last_period
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_ABI = load_ccnl("bancari-abi")
_ONE = Decimal(1)
_HALF = Decimal("0.5")
_START = date(2026, 3, 1)


def _rules(window: bool) -> SicknessRules:
    work = with_window_counting(_ABI, window).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


def _treatment(months: int, used: int, *, window: bool = True) -> YearTreatment:
    earlier = SicknessEpisode(
        "a", date(2024, 1, 1), date(2024, 1, 1) + timedelta(days=used - 1)
    )
    episode = SicknessEpisode("e", _START, _START + timedelta(days=299))
    worker = SicknessWorker(
        seniority=SeniorityFact(months, _START, SenioritySource.PAYSLIP)
    )
    return YearTreatment(_rules(window), episode, (earlier,), worker, lambda _: _ONE)


def _day(treatment: YearTreatment, nth: int) -> tuple[bool, Decimal, Decimal]:
    result = treatment.day(nth, _START + timedelta(days=nth - 1))
    return result.beyond_comporto, result.rate, result.carenza_rate


@pytest.mark.parametrize(
    ("nth", "expected"),
    [
        (30, (False, _ONE, _ONE)),
        (31, (False, _ONE, _ONE)),
        (60, (False, _ONE, _ONE)),
        (61, (False, _HALF, _HALF)),
        (180, (False, _HALF, _HALF)),
        (181, (True, _ONE, _ONE)),
    ],
)
def test_over_ten_years_two_months_full_and_four_at_half(
    nth: int, expected: tuple[bool, Decimal, Decimal]
) -> None:
    """156 months of seniority, 390 of 420 days used."""
    assert _day(_treatment(156, 390), nth) == expected


@pytest.mark.parametrize(
    ("months", "nth", "expected"),
    [
        (48, 30, (False, _ONE, _ONE)),
        (48, 31, (False, _HALF, _HALF)),
        (48, 90, (False, _HALF, _HALF)),
        (48, 91, (True, _ONE, _ONE)),
        (119, 31, (False, _HALF, _HALF)),
    ],
)
def test_up_to_ten_years_one_month_full_and_two_at_half(
    months: int, nth: int, expected: tuple[bool, Decimal, Decimal]
) -> None:
    """48 months: 210 of 240 days used; 119 months: 330 of 300, 30 past it."""
    used = 210 if months == 48 else 330
    assert _day(_treatment(months, used), nth) == expected


def test_the_counting_of_each_illness_has_no_statutory_days() -> None:
    """Art. 66 c. 1: day 181 of an illness of 180 days is past the comporto."""
    treatment = _treatment(48, 10, window=False)
    assert _day(treatment, 181)[0]


def test_without_the_rule_the_comporto_ends() -> None:
    """A window CCNL without the statutory rule: day 31 is past it."""
    rules = _rules(window=True).model_copy(update={"last_period_minimum": None})
    treatment = _treatment(48, 210)
    plain = YearTreatment(
        rules, treatment.episode, treatment.earlier, treatment.worker, lambda _: _ONE
    )
    assert _day(plain, 31)[0]


@pytest.mark.parametrize(
    ("months", "nth", "beyond", "mode", "rate"),
    [
        (119, 30, True, "both", _ONE),
        (119, 31, True, "both", _HALF),
        (120, 31, True, "both", _ONE),
        (120, 180, True, "both", _HALF),
        (120, 181, True, "both", None),
        (120, 31, False, "both", None),
        (120, 31, True, "no_minimum", None),
        (120, 31, True, "no_window", None),
    ],
)
def test_the_statutory_minimum_replaces_only_an_eligible_day(
    months: int,
    nth: int,
    *,
    beyond: bool,
    mode: str,
    rate: Decimal | None,
) -> None:
    """The statutory band supplies both rates only after a summed comporto."""
    rules = _rules(window=True)
    if mode == "no_minimum":
        rules = rules.model_copy(update={"last_period_minimum": None})
    elif mode == "no_window":
        rules = rules.model_copy(update={"comporto_windows": ()})
    old = CcnlDay(
        beyond_comporto=beyond, rate=Decimal(".7"), carenza_rate=Decimal(".3")
    )
    found = last_period(rules, months, nth, old)
    if rate is None:
        assert found is old
    else:
        assert found == CcnlDay(beyond_comporto=False, rate=rate, carenza_rate=rate)


def test_the_bands_start_at_zero_and_increase() -> None:
    """A first band after 0 months, or two at the same seniority, fail."""
    band = MinimumBand(seniority_months_from=0, full_days=30, reduced_days=60)
    later = MinimumBand(seniority_months_from=120, full_days=60, reduced_days=120)
    for bands in ((later,), (band, band)):
        with pytest.raises(ValueError, match="start at 0 months and increase"):
            LastPeriodMinimum(reduced_rate=_HALF, bands=bands)
    rule = LastPeriodMinimum(reduced_rate=_HALF, bands=(band, later))
    assert rule.rate(120, 60) == _ONE
    assert rule.rate(120, 61) == _HALF
    assert rule.rate(120, 181) is None
