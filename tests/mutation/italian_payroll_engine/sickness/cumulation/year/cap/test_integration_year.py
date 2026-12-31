"""Pulizia artigianato art. 44: 180 days of integration in the calendar year.

Hand oracle (CCNL 18 September 2014, p. 26: "per la durata massima di 180
giorni nell'anno solare (1° gennaio — 31 dicembre)"):

- 100 sick days from 1 February, then an illness from 1 July: its day 80 (18
  September) is the 180th sick day of the year, integrated; its day 81 is
  the 181st, not integrated, and still within the comporto of 274 days;
- an illness from 1 November 2026: day 61 (31 December) is integrated after
  130 days earlier in the year, while 1 January 2027 opens a new count;
- the cap leaves the comporto alone.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay, SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.cap.rules import year_capped
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates

_ONE = Decimal(1)
_ZERO = Decimal(0)


def _pulizia() -> SicknessRules:
    work = load_ccnl("pulizia-artigianato-confartigianato").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


def _episode(name: str, start: date, days: int) -> SicknessEpisode:
    return SicknessEpisode(name, start, start + timedelta(days=days - 1))


def _year(
    episode: SicknessEpisode,
    *earlier: SicknessEpisode,
    known_from: date | None = None,
) -> YearTreatment:
    return YearTreatment(
        _pulizia(),
        episode,
        earlier,
        SicknessWorker(known_from=known_from),
        lambda _i: _ONE,
    )


def _treat(episode: SicknessEpisode, nth: int, *earlier: SicknessEpisode) -> CcnlDay:
    return _year(episode, *earlier).day(
        nth, episode.started_on + timedelta(days=nth - 1)
    )


def test_the_bundle_caps_the_year_not_the_illness() -> None:
    """180 days of the calendar year, no tier of the seventh month."""
    rules = _pulizia()

    assert rules.integration_year_days == 180
    assert rules.tiers == ()
    assert rules.max_duration_days == 274
    assert rules.counts_the_year


@pytest.mark.parametrize(
    ("nth", "expected"),
    [
        (80, CcnlDay(beyond_comporto=False, rate=_ONE, carenza_rate=_ONE)),
        (81, CcnlDay(beyond_comporto=False, rate=_ZERO, carenza_rate=_ZERO)),
        (120, CcnlDay(beyond_comporto=False, rate=_ZERO, carenza_rate=_ZERO)),
    ],
)
def test_two_illnesses_of_a_year_share_the_180_days(
    nth: int, expected: CcnlDay
) -> None:
    """100 days in February-May, the second illness stops at day 80."""
    earlier = _episode("a", date(2026, 2, 1), 100)
    episode = _episode("b", date(2026, 7, 1), 150)

    assert _treat(episode, nth, earlier) == expected


@pytest.mark.parametrize(
    ("nth", "rate"),
    [(50, _ONE), (51, _ZERO), (61, _ZERO), (62, _ONE), (100, _ONE)],
)
def test_a_new_year_opens_a_new_count(nth: int, rate: Decimal) -> None:
    """130 days earlier in 2026; from 1 January 2027 the count restarts."""
    earlier = _episode("a", date(2026, 3, 1), 130)
    episode = _episode("b", date(2026, 11, 1), 120)

    assert _treat(episode, nth, earlier).rate == rate


def test_the_one_illness_within_the_year_is_paid_to_day_180() -> None:
    """Without earlier illnesses the cap is the 180th day of the illness."""
    episode = _episode("a", date(2026, 1, 10), 200)

    assert _treat(episode, 180).rate == _ONE
    assert _treat(episode, 181).rate == _ZERO


def test_an_unknown_start_of_the_year_is_reported() -> None:
    """A history known from 1 March could miss sick days of the year."""
    episode = _episode("a", date(2026, 6, 1), 10)

    assert _year(episode, known_from=date(2026, 3, 1)).history_reach


@pytest.mark.parametrize(
    ("known_from", "reach"), [(date(2026, 1, 1), False), (date(2026, 1, 2), True)]
)
def test_a_cap_alone_reaches_back_to_1_january(
    known_from: date, *, reach: bool
) -> None:
    """Without a window, the history is complete from 1 January."""
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        integration_year_days=180,
    )
    episode = _episode("a", date(2026, 6, 1), 10)
    worker = SicknessWorker(known_from=known_from)

    year = YearTreatment(rules, episode, (), worker, lambda _i: _ONE)

    assert year.history_reach is reach


def test_year_capped_keeps_the_day_without_a_cap() -> None:
    """Rules without a cap never read the days of the year."""
    rules = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)
    day = CcnlDay(beyond_comporto=True, rate=_ONE, carenza_rate=_ONE)

    def unread() -> int:
        raise AssertionError

    assert year_capped(rules, unread, day) is day
    assert not rules.counts_the_year


@pytest.mark.parametrize(("days", "capped"), [(9, False), (10, False), (11, True)])
def test_year_capped_at_the_boundary(days: int, *, capped: bool) -> None:
    """The cap-th day is integrated, the next is not; comporto unchanged."""
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        integration_year_days=10,
    )
    day = CcnlDay(beyond_comporto=True, rate=Decimal("0.5"), carenza_rate=_ONE)

    result = year_capped(rules, lambda: days, day)

    expected = (_ZERO, _ZERO) if capped else (Decimal("0.5"), _ONE)
    assert (result.rate, result.carenza_rate) == expected
    assert result.beyond_comporto


def _cap_rules(*, exempt: bool, cap: int) -> SicknessRules:
    return SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        integration_year_days=cap,
        integration_year_hospital_exempt=exempt,
    )


_STAYED = SicknessEpisode(
    "a",
    date(2026, 3, 2),
    date(2026, 3, 11),
    hospital_stays=((date(2026, 3, 2), date(2026, 3, 4)),),
)


@pytest.mark.parametrize(
    ("exempt", "today", "capped"),
    [
        (True, date(2026, 3, 4), False),
        (True, date(2026, 3, 11), True),
        (False, date(2026, 3, 4), True),
    ],
    ids=["exempt-stay", "exempt-home", "stay-not-exempt"],
)
def test_a_hospital_day_past_the_cap(
    *, exempt: bool, today: date, capped: bool
) -> None:
    """Only a cap that leaves the stays out keeps the day of a stay."""
    day = CcnlDay(beyond_comporto=False, rate=_ONE, carenza_rate=_ONE)

    result = year_capped(
        _cap_rules(exempt=exempt, cap=5), lambda: 20, day, (_STAYED,), today
    )

    assert (result.rate == _ZERO) is capped


@pytest.mark.parametrize(
    ("exempt", "year_days", "capped"),
    [(True, 8, False), (True, 9, True), (False, 6, True)],
    ids=["exempt-7-counted", "exempt-8-counted", "not-exempt-6"],
)
def test_the_cap_leaves_the_stays_of_the_year_out(
    *, exempt: bool, year_days: int, capped: bool
) -> None:
    """A stay of 3 days in the year: the cap of 5 counts the days less 3."""
    day = CcnlDay(beyond_comporto=False, rate=_ONE, carenza_rate=_ONE)
    rules = _cap_rules(exempt=exempt, cap=5)

    result = year_capped(rules, lambda: year_days, day, (_STAYED,), date(2026, 3, 11))

    assert (result.rate == _ZERO) is capped


def test_the_stays_of_a_past_year_count() -> None:
    """Only the stays from 1 January of the day leave the count."""
    day = CcnlDay(beyond_comporto=False, rate=_ONE, carenza_rate=_ONE)
    rules = _cap_rules(exempt=True, cap=5)

    result = year_capped(rules, lambda: 6, day, (_STAYED,), date(2027, 1, 5))

    assert result.rate == _ZERO


def test_without_the_date_the_stays_are_not_read() -> None:
    """No date of the day: the cap counts every sick day."""
    day = CcnlDay(beyond_comporto=False, rate=_ONE, carenza_rate=_ONE)
    rules = _cap_rules(exempt=True, cap=5)

    assert year_capped(rules, lambda: 6, day, (_STAYED,)).rate == _ZERO


def _exempt_day(
    episode: SicknessEpisode, nth: int, *earlier: SicknessEpisode
) -> CcnlDay:
    year = YearTreatment(
        _cap_rules(exempt=True, cap=5),
        episode,
        earlier,
        SicknessWorker(),
        lambda _i: _ONE,
    )
    return year.day(nth, episode.started_on + timedelta(days=nth - 1))


def test_a_day_in_hospital_past_the_cap_keeps_the_integration() -> None:
    """10 days at home in January, then a stay: its first day is integrated."""
    start = date(2026, 3, 2)
    stay = SicknessEpisode(
        "b", start, start + timedelta(days=2), hospital_stays=((start, start),)
    )

    assert _exempt_day(stay, 1, _episode("a", date(2026, 1, 5), 10)).rate == _ONE
    assert _exempt_day(stay, 2, _episode("a", date(2026, 1, 5), 10)).rate == _ZERO


@pytest.mark.parametrize(("nth", "rate"), [(2, _ONE), (3, _ZERO)], ids=["5th", "6th"])
def test_the_stays_of_an_earlier_illness_leave_the_count(
    nth: int, rate: Decimal
) -> None:
    """6 days in January, 3 of them in hospital: the March days count from 3."""
    january = date(2026, 1, 5)
    earlier = SicknessEpisode(
        "a",
        january,
        january + timedelta(days=5),
        hospital_stays=((january, january + timedelta(days=2)),),
    )

    assert _exempt_day(_episode("b", date(2026, 3, 2), 3), nth, earlier).rate == rate


def test_a_cap_alone_counts_the_year() -> None:
    """The cap opens the counted treatment even without a comporto window."""
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        integration_year_days=180,
    )

    assert rules.counts_the_year


def test_a_cap_is_not_a_cumulation_rule() -> None:
    """A cumulation counts its own pay: the cap is refused with it."""
    with pytest.raises(ValidationError, match="cumulation"):
        SicknessRules(
            carenza_integration_rate=_ONE,
            full_pay_integration_rate=_ONE,
            integration_year_days=180,
            cumulation=SicknessCumulation.model_validate({
                "window_years": 3,
                "reduced_integration_rate": "0.5",
                "bands": [
                    {
                        "seniority_months_from": 0,
                        "full_pay_days": 60,
                        "comporto_days": 180,
                    }
                ],
            }),
        )


def test_the_cap_must_be_positive() -> None:
    """Zero days of integration is not a cap."""
    with pytest.raises(ValidationError):
        SicknessRules(
            carenza_integration_rate=_ONE,
            full_pay_integration_rate=_ONE,
            integration_year_days=0,
        )


@pytest.mark.parametrize(("cap", "counted"), [(180, True), (None, False)])
def test_the_cap_alone_opens_the_counted_treatment(
    cap: int | None, *, counted: bool
) -> None:
    """A per-episode CCNL with only the cap still counts over episodes."""
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        integration_year_days=cap,
    )
    pay = SickPayRules(
        inps=cast("InpsSickPayRates", None),
        inps_cover=True,
        ccnl=rules,
    )
    episode = _episode("a", date(2026, 6, 1), 10)

    assert (pay.year(episode, SicknessHistory((episode,))) is not None) is counted


@pytest.mark.parametrize(
    ("treatment", "listed", "paid"),
    [(True, True, True), (True, False, False), (False, True, False)],
)
def test_a_treatment_day_past_the_180(
    treatment: bool, listed: bool, paid: bool
) -> None:
    """FISM art. 69: the days of a life-saving therapy are out of the 180.

    Day 181 of an illness from 1 January 2026 is 30 June.
    """
    day = date(2026, 6, 30)
    whole = _episode("ill", date(2026, 1, 1), 200)
    episode = SicknessEpisode(
        "ill",
        whole.started_on,
        whole.ended_on,
        excluded_comporto_days=(day,) if listed else (),
    )
    rules = _pulizia().model_copy(update={"excluded_treatment_days": treatment})
    year = YearTreatment(rules, episode, (), SicknessWorker(), lambda _i: _ONE)

    assert (year.day(181, day).rate > 0) is paid
    assert year.day(182, day + timedelta(days=1)).rate == 0
