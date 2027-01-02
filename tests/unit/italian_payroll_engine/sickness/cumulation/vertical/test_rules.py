"""Unimatica-Confapi art. 27: the sickness limits of a vertical part time.

Text signed on 9 July 2018, p. 26: 129 days of a week of five in place of 180
and 154 of a week of six, as many again at a half for the six months of the
article (a reading), 325 and 390 of comporto, in proportion to
the hours of the worker over those of the full time.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkPattern
from italian_payroll_engine.sickness.cumulation.doubling.rules import (
    doubled_window_days,
)
from italian_payroll_engine.sickness.cumulation.exclusions.rules import excluded_days
from italian_payroll_engine.sickness.cumulation.limits.rules import counter
from italian_payroll_engine.sickness.cumulation.vertical.models import (
    VerticalLimits,
    VerticalWeek,
)
from italian_payroll_engine.sickness.cumulation.vertical.rules import (
    counts_agreed_days,
    proportional_limit,
    with_vertical_limits,
)
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )


def _cumulation() -> SicknessCumulation:
    work = load_ccnl("informatica-pmi-unimatica").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.sickness_rules.cumulation is not None
    return work.sickness_rules.cumulation


_CUMULATION = _cumulation()
_HOLIDAYS = load_national_holidays()
_DAY, _OFF = Decimal("7.8"), Decimal(0)
_FIRST, _LAST = date(2025, 1, 1), date(2025, 12, 31)


def _worker(
    days: int = 3,
    week: int | None = 5,
    share: str = "0.6",
    months: frozenset[int] | None = None,
    term: int | None = None,
) -> SicknessWorker:
    hours = tuple([_DAY] * days + [_OFF] * (7 - days))
    return SicknessWorker(
        week_days=week,
        holidays=_HOLIDAYS,
        contract_months=term,
        hours_share=Decimal(share),
        work_pattern=WorkPattern(hours, months=months),
    )


def test_proportional_calendar_comporto() -> None:
    """Option off or horizontal leaves the calendar ceiling unchanged."""
    enabled = _CUMULATION.model_copy(
        update={
            "vertical_comporto_proportion": _CUMULATION.vertical.provenance
            if _CUMULATION.vertical
            else None
        }
    )
    assert proportional_limit(_CUMULATION, _worker(), 365) == 365
    assert proportional_limit(enabled, _worker(5), 365) == 365
    assert proportional_limit(enabled, _worker(3), 365) == 219
    assert (
        proportional_limit(enabled, _worker(5, months=frozenset({1, 2, 3})), 365) == 54
    )


@pytest.mark.parametrize(
    ("worker", "limits"),
    [
        pytest.param(_worker(), (77, 155, 195), id="three-days-of-five"),
        pytest.param(_worker(4, None, "0.8"), (103, 207, 260), id="week-not-stated"),
        pytest.param(_worker(3, 6, "0.5"), (77, 155, 195), id="three-days-of-six"),
        pytest.param(
            _worker(5, 5, "1", frozenset({1, 2, 3, 4, 5, 6})),
            (64, 130, 162),
            id="six-months-of-the-year",
        ),
        pytest.param(_worker(1, 5, "0.001"), (1, 2, 1), id="at-least-a-day"),
    ],
)
def test_the_limits_in_agreed_days(
    worker: SicknessWorker, limits: tuple[int, int, int]
) -> None:
    """Whole pay, first day without pay and days the job is kept."""
    (band,) = with_vertical_limits(_CUMULATION, worker).bands
    (step,) = band.steps

    assert (band.full_pay_days, step.day_from, band.comporto_days) == limits
    assert step.integration_rate == 0


@pytest.mark.parametrize(
    "worker",
    [
        pytest.param(SicknessWorker(week_days=5), id="no-pattern"),
        pytest.param(_worker(5, 5, "0.5"), id="every-day-of-the-week"),
    ],
)
def test_any_other_worker_keeps_the_calendar(worker: SicknessWorker) -> None:
    """A horizontal part time has the limits of the article, by the calendar."""
    assert not counts_agreed_days(_CUMULATION, worker)
    assert with_vertical_limits(_CUMULATION, worker) is _CUMULATION
    assert counter(_CUMULATION, worker)(_FIRST, _LAST) == 365


def test_a_ccnl_without_the_table_keeps_the_calendar() -> None:
    """The clause is of the CCNL, not of the law."""
    plain = _CUMULATION.model_copy(update={"vertical": None})

    assert with_vertical_limits(plain, _worker()) is plain
    assert counter(plain, _worker())(_FIRST, _LAST) == 365


def test_the_other_durations_take_the_rate_of_the_table() -> None:
    """A quarter of twelve months is 90 days, x 129 / 180 x 0.6 = 38.7."""
    found = with_vertical_limits(_CUMULATION, _worker(term=12))

    assert found.fixed_term_comporto_days == 38
    assert found.fixed_term_comporto_share is None
    assert found.disability is not None
    assert [b.extra_days for b in found.disability.bands] == [38]
    permanent = with_vertical_limits(_CUMULATION, _worker())
    assert permanent.fixed_term_comporto_days is None
    bare = _CUMULATION.model_copy(update={"disability": None})
    assert with_vertical_limits(bare, _worker()).disability is None


def test_the_counts_are_of_the_agreed_days() -> None:
    """Monday to Wednesday: two weeks are six days, a holiday apart."""
    days = counter(_CUMULATION, _worker())

    assert days(date(2025, 3, 3), date(2025, 3, 16)) == 6
    assert days(date(2025, 4, 21), date(2025, 4, 27)) == 2
    short = [
        SicknessEpisode(f"e{n}", start, start + timedelta(days=2))
        for n in range(6)
        for start in [date(2025, 2, 4) + timedelta(days=14 * n)]
    ]
    rule = _CUMULATION.short_doubled
    assert doubled_window_days(rule, short, _FIRST, _LAST, days) == 4
    assert doubled_window_days(rule, short, _FIRST, _LAST) == 6
    stay = SicknessEpisode(
        "s",
        date(2025, 3, 3),
        date(2025, 3, 16),
        hospital_stays=((date(2025, 3, 3), date(2025, 3, 16)),),
    )
    for rest in (None, _CUMULATION.excluded_from_counts):
        found = excluded_days(
            (stay,), _FIRST, _LAST, hospital=True, other=rest, days=days
        )
        assert found == 6


def test_the_table_is_checked() -> None:
    """The days paid stay within the comporto, the two weeks are five and six."""
    table = _CUMULATION.vertical
    assert table is not None
    assert table.weeks is not None
    five, six = table.weeks
    with pytest.raises(ValidationError, match="must be within the comporto"):
        VerticalWeek(week_days=5, full_pay_days=2, reduced_days=2, comporto_days=3)
    VerticalWeek(week_days=5, full_pay_days=2, reduced_days=2, comporto_days=4)
    with pytest.raises(ValidationError, match="the week of 5 days, then the one of 6"):
        VerticalLimits(weeks=(six, five), provenance=table.provenance)


@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_a_cap_of_the_year_cuts_the_comporto_alone() -> None:
    """Chimica art. 3 D 16: 292 days, still of the calendar."""
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    cumulation = work.sickness_rules.cumulation
    assert cumulation is not None
    capped = with_vertical_limits(cumulation, _worker())

    assert [b.comporto_days for b in capped.bands] == [240, 292, 292]
    assert [b.steps[0].day_from for b in capped.bands] == [241, 293, 293]
    assert [b.full_pay_days for b in capped.bands] == [90, 120, 150]
    assert capped.term_bands == cumulation.term_bands
    assert not counts_agreed_days(cumulation, _worker())
    assert with_vertical_limits(cumulation, _worker(days=5)) is cumulation


def test_the_limits_are_the_weeks_or_the_share() -> None:
    """Neither or both are refused."""
    rule = _CUMULATION.vertical
    assert rule is not None
    for weeks, share in ((None, None), (rule.weeks, Decimal("0.8"))):
        with pytest.raises(ValidationError, match="the weeks or the share of the year"):
            VerticalLimits(weeks=weeks, year_share=share, provenance=rule.provenance)
    for taken in ({"weeks": rule.weeks}, {"year_share": Decimal("0.8")}):
        with pytest.raises(ValidationError, match="or the days worked"):
            VerticalLimits.model_validate({
                **taken,
                "days_worked": True,
                "provenance": rule.provenance,
            })


def _by_days() -> SicknessCumulation:
    """Return bands of 502 days paid of 609, of 730 each for a grave illness.

    Returns:
        The cumulation with the limits in proportion to the days worked.
    """
    rule = _CUMULATION.vertical
    assert rule is not None
    band = _CUMULATION.bands[0].model_copy(
        update={
            "full_pay_days": 502,
            "comporto_days": 609,
            "serious_full_pay_days": 730,
            "serious_comporto_days": 730,
            "steps": (),
        }
    )
    plain = band.model_copy(
        update={"serious_full_pay_days": None, "serious_comporto_days": None}
    )
    limits = VerticalLimits(days_worked=True, provenance=rule.provenance)
    return _CUMULATION.model_copy(update={"bands": (band, plain), "vertical": limits})


@pytest.mark.parametrize(
    ("worker", "expected"),
    [
        (_worker(3, share="0.3"), (301, 365, 438, 438)),
        (_worker(3, week=6), (251, 304, 365, 365)),
        (_worker(3, week=None), (301, 365, 438, 438)),
        (_worker(5, months=frozenset(range(1, 5))), (167, 203, 243, 243)),
        (_worker(7, months=frozenset(range(1, 7))), (251, 304, 365, 365)),
        (_worker(3, months=frozenset(range(1, 7))), (150, 182, 219, 219)),
    ],
    ids=["mixed", "six-days", "no-week", "four-months", "every-day", "days-and-months"],
)
def test_the_days_worked_cut_every_limit(
    worker: SicknessWorker, expected: tuple[int, int, int, int]
) -> None:
    """Three days of five are 60% whatever their hours: 301 of 502 days.

    Four months of twelve are a third: 609 / 3 = 203 exactly.
    """
    cumulation = _by_days()
    first, second = with_vertical_limits(cumulation, worker).bands

    assert (
        first.full_pay_days,
        first.comporto_days,
        first.serious_full_pay_days,
        first.serious_comporto_days,
    ) == expected
    assert (second.full_pay_days, second.comporto_days) == expected[:2]
    assert second.serious_full_pay_days is None
    assert second.serious_comporto_days is None
    assert not counts_agreed_days(cumulation, worker)


def test_the_months_alone_and_a_horizontal_part_time() -> None:
    """Six months without days halve the limits; five days of five keep them."""
    cumulation = _by_days()
    half = SicknessWorker(
        week_days=5, work_pattern=WorkPattern(months=frozenset(range(1, 7)))
    )

    assert with_vertical_limits(cumulation, half).bands[0].comporto_days == 304
    assert with_vertical_limits(cumulation, _worker(5)) is cumulation
