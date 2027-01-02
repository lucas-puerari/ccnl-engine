"""Sick pay counted over the calendar year: comporto and carenza by event."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityBand,
    DisabilityExtension,
)
from italian_payroll_engine.sickness.comporto.models import ComportoBand, ComportoWindow
from italian_payroll_engine.sickness.cumulation.handlers import UNSUMMED, year_issues
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.condition.models import CarenzaByEvent
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    max_duration_days=180,
    comporto_calendar_year=True,
    carenza_by_event=CarenzaByEvent(
        from_event=3, rates=(Decimal("0.66"), Decimal("0.50"), Decimal(0))
    ),
)


def _episode(
    name: str,
    start: date,
    days: int,
    *,
    exempt: bool | None = False,
    relapse_of: str | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        name,
        start,
        date.fromordinal(start.toordinal() + days - 1),
        relapse_of=relapse_of,
        short_absence_exempt=exempt,
    )


def _year(
    episode: SicknessEpisode,
    *earlier: SicknessEpisode,
    rules: SicknessRules = _RULES,
    known_from: date | None = None,
    seniority: SeniorityFact | None = None,
    offset: int = 0,
) -> YearTreatment:
    worker = SicknessWorker(seniority=seniority, known_from=known_from)
    return YearTreatment(rules, episode, earlier, worker, lambda _i: _ONE, offset)


def _earlier(count: int, **kwargs: object) -> tuple[SicknessEpisode, ...]:
    return tuple(
        _episode(f"e{n}", date(2026, 1 + n, 5), 2, **kwargs)  # type: ignore[arg-type]
        for n in range(count)
    )


@pytest.mark.parametrize(
    ("before", "rate"),
    [(0, "1"), (1, "1"), (2, "0.66"), (3, "0.50"), (4, "0"), (6, "0")],
)
def test_the_carenza_falls_with_the_events_of_the_year(before: int, rate: str) -> None:
    """Art. 187: 100% for two events, then 66%, 50% and nothing."""
    year = _year(_episode("now", date(2026, 6, 1), 3), *_earlier(before))
    assert year.carenza_rate == Decimal(rate)
    assert not year.exemption_reach


def test_exempt_relapses_and_other_years_are_not_counted() -> None:
    """An exempt event, a relapse and an event of 2025 leave the rank at 1."""
    earlier = (
        _episode("x", date(2026, 1, 5), 2, exempt=True),
        _episode("r", date(2026, 2, 5), 2, relapse_of="x"),
        _episode("old", date(2025, 3, 5), 2),
    )
    year = _year(_episode("now", date(2026, 6, 1), 3), *earlier)
    assert year.carenza_rate == _ONE


def test_an_exempt_episode_keeps_the_full_carenza() -> None:
    """Its own exemption makes the episode's carenza unreduced."""
    exempt = _year(_episode("now", date(2026, 6, 1), 3, exempt=True), *_earlier(4))
    assert exempt.carenza_rate == _ONE
    assert not exempt.exemption_reach


@pytest.mark.parametrize(
    ("relapse_of", "rate"),
    [("e3", "0.50"), ("e1", "1"), ("gone", "1")],
    ids=["fourth-event", "second-event", "event-not-recorded"],
)
def test_a_relapse_takes_the_rank_of_its_event(relapse_of: str, rate: str) -> None:
    """A relapse continues its event (Art. 187): the event's rank, not its own.

    Of four events, e3 is the fourth (50%) and e1 the second (100%); a
    relapse of an event the history does not hold keeps the full rate.
    """
    relapse = _year(
        _episode("now", date(2026, 6, 1), 3, relapse_of=relapse_of), *_earlier(4)
    )
    assert relapse.carenza_rate == Decimal(rate)


@pytest.mark.parametrize(
    ("own", "earlier_exempt"),
    [(None, False), (False, None)],
    ids=["own-unknown", "earlier-unknown"],
)
def test_an_unstated_exemption_pays_the_higher_carenza(
    own: bool | None, earlier_exempt: bool | None
) -> None:
    """The rank is unsure: the higher carenza is paid and the fact named."""
    year = _year(
        _episode("now", date(2026, 6, 1), 3, exempt=own),
        *_earlier(2, exempt=earlier_exempt),
    )
    assert year.exemption_reach
    assert year.carenza_rate == (_ONE if earlier_exempt is None else Decimal("0.66"))


_APPRENTICE = SicknessRules(
    carenza_integration_rate=Decimal("0.6"),
    full_pay_integration_rate=Decimal(0),
    max_duration_days=180,
    comporto_calendar_year=True,
    carenza_by_event=CarenzaByEvent(
        from_event=7, rates=(Decimal(0),), exemptions=False
    ),
)


@pytest.mark.parametrize(
    ("before", "exempt", "rate"),
    [
        (5, False, "0.6"),
        (6, False, "0"),
        (6, None, "0"),
        (6, True, "0"),
    ],
    ids=["sixth-event", "seventh-event", "unstated-flags", "exempt-flags"],
)
def test_a_count_without_exemptions_counts_every_event(
    before: int, exempt: bool | None, rate: str
) -> None:
    """Commercio Art. 54 a): 60% for six events a year, no exempt event.

    An exemption flag, stated or not, neither lifts the cap nor names a fact.
    """
    year = _year(
        _episode("now", date(2026, 8, 3), 3, exempt=exempt),
        *_earlier(before, exempt=exempt),
        rules=_APPRENTICE,
    )
    assert year.carenza_rate == Decimal(rate)
    assert not year.exemption_reach


def test_the_comporto_sums_the_sick_days_of_the_year() -> None:
    """180 days in the calendar year: 150 earlier days leave 30 to the episode."""
    earlier = _episode("long", date(2026, 1, 1), 150)
    year = _year(_episode("now", date(2026, 7, 1), 40), earlier)
    assert not year.day(30, date(2026, 7, 30)).beyond_comporto
    assert year.day(31, date(2026, 7, 31)).beyond_comporto
    assert year.year_days(date(2026, 7, 31)) == 181


def test_a_per_episode_comporto_reads_the_index() -> None:
    """Without the calendar-year count the index of the episode decides."""
    rules = _RULES.model_copy(update={"comporto_calendar_year": False})
    earlier = _episode("long", date(2026, 1, 1), 150)
    year = _year(_episode("now", date(2026, 7, 1), 40), earlier, rules=rules)
    assert not year.day(40, date(2026, 8, 9)).beyond_comporto


def test_a_history_known_after_new_year_could_change_the_count() -> None:
    """Days before the known history may hold events or sick days of the year."""
    episode = _episode("now", date(2026, 6, 1), 3)
    assert _year(episode, known_from=date(2026, 3, 1)).history_reach
    assert not _year(episode, known_from=date(2026, 1, 1)).history_reach
    assert not _year(episode).history_reach


def test_without_events_the_carenza_is_the_rule_rate() -> None:
    """A calendar-year comporto alone leaves the carenza at its rate."""
    rules = _RULES.model_copy(update={"carenza_by_event": None})
    year = _year(_episode("now", date(2026, 6, 1), 3), *_earlier(4), rules=rules)
    assert year.carenza_rate == _ONE
    assert not year.exemption_reach


_ANCE = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    max_duration_days=365,
    comporto_windows=(
        ComportoWindow(seniority_months_from=0, window_months=20, comporto_days=270),
        ComportoWindow(seniority_months_from=42, window_months=24, comporto_days=365),
    ),
)


@pytest.mark.parametrize(
    ("hired", "earlier_start", "last_kept", "first_past"),
    [
        # Three years: 270 days in the 20 months to the day.  The 200 days
        # from 1 Feb 2025 fall in the window of 1 Jun 2026 (from 2 Oct
        # 2024): 70 days more, to 9 Aug, are kept, 10 Aug is past them.
        (date(2023, 6, 1), date(2025, 2, 1), date(2026, 8, 9), date(2026, 8, 10)),
        # Earlier days that left the 20 months no longer count: from
        # 1 Feb 2024 (to 18 Aug 2024) none lie in the window of 1 Jun 2026,
        # and 270 days of the episode run to 25 Feb 2027.
        (date(2023, 6, 1), date(2024, 2, 1), date(2027, 2, 25), date(2027, 2, 26)),
        # Five years: 365 days in the 24 months.  The 200 days from
        # 1 Feb 2025 (to 19 Aug 2025) are in the window: 165 days more,
        # to 12 Nov 2026, are kept.
        (date(2021, 6, 1), date(2025, 2, 1), date(2026, 11, 12), date(2026, 11, 13)),
    ],
    ids=["window-of-20-months", "days-out-of-the-window", "window-of-24-months"],
)
def test_the_window_comporto_sums_the_sick_days_of_its_months(
    hired: date, earlier_start: date, last_kept: date, first_past: date
) -> None:
    """Edilizia ANCE Art. 26: nine months in 20, twelve in 24 past 3.5 years."""
    seniority = SeniorityFact.since(hired, SenioritySource.PAYSLIP)
    earlier = _episode("before", earlier_start, 200)
    year = _year(
        _episode("now", date(2026, 6, 1), 400),
        earlier,
        rules=_ANCE,
        seniority=seniority,
    )
    index = (last_kept - date(2026, 6, 1)).days + 1
    assert not year.day(index, last_kept).beyond_comporto
    assert year.day(index + 1, first_past).beyond_comporto


def test_the_illness_limit_holds_under_a_longer_window() -> None:
    """Metalmeccanico artigianato Art. 61: 9 months for one illness, 10 in 24."""
    rules = _ANCE.model_copy(
        update={
            "max_duration_days": 270,
            "comporto_windows": (
                ComportoWindow(
                    seniority_months_from=0, window_months=24, comporto_days=300
                ),
            ),
        }
    )
    year = _year(_episode("now", date(2026, 6, 1), 300), rules=rules)
    assert not year.day(270, date(2027, 2, 25)).beyond_comporto
    assert year.day(271, date(2027, 2, 26)).beyond_comporto


@pytest.mark.parametrize(
    ("excluded", "last_kept", "first_past"),
    [
        # The 100 hospital days of the earlier episode leave the window: 100
        # of its days count, 260 of the episode from 1 Jun 2026 are kept.
        (True, date(2027, 2, 15), date(2027, 2, 16)),
        # Counted, the 200 days leave 160: to 7 Nov 2026.
        (False, date(2026, 11, 7), date(2026, 11, 8)),
    ],
    ids=["hospital-left-out", "hospital-counted"],
)
def test_a_window_may_leave_out_the_hospital_stays(
    excluded: bool, last_kept: date, first_past: date
) -> None:
    """Federcasa art. 51 c. 3: 360 days in 36 months, hospital stays out."""
    window = ComportoWindow(
        seniority_months_from=0,
        window_months=36,
        comporto_days=360,
        hospital_excluded=excluded,
    )
    rules = _ANCE.model_copy(
        update={"max_duration_days": 365, "comporto_windows": (window,)}
    )
    start = date(2025, 2, 1)
    earlier = SicknessEpisode(
        "before",
        start,
        date(2025, 8, 19),
        hospital_stays=((start, date(2025, 5, 11)),),
    )
    episode = _episode("now", date(2026, 6, 1), 300)
    year = _year(episode, earlier, rules=rules)
    kept = (last_kept - date(2026, 6, 1)).days + 1

    assert not year.day(kept, last_kept).beyond_comporto
    assert year.day(kept + 1, first_past).beyond_comporto


def test_a_history_known_within_the_window_could_change_the_count() -> None:
    """The 20 months before 1 Jun 2026 start on 2 Oct 2024."""
    episode = _episode("now", date(2026, 6, 1), 3)
    assert _year(episode, rules=_ANCE, known_from=date(2024, 10, 3)).history_reach
    assert not _year(episode, rules=_ANCE, known_from=date(2024, 10, 2)).history_reach


def test_windows_must_start_at_no_seniority_and_increase() -> None:
    """A first window from 12 months is refused."""
    window = ComportoWindow(
        seniority_months_from=12, window_months=20, comporto_days=270
    )
    with pytest.raises(ValidationError, match="comporto windows must start at 0"):
        SicknessRules(
            carenza_integration_rate=_ONE,
            full_pay_integration_rate=_ONE,
            comporto_windows=(window,),
        )


_ABI = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    comporto_bands=(
        ComportoBand(seniority_months_from=0, comporto_days=180),
        ComportoBand(seniority_months_from=61, comporto_days=240),
        ComportoBand(seniority_months_from=301, comporto_days=660),
    ),
)


@pytest.mark.parametrize(
    ("hired", "offset", "last_kept", "reach"),
    [
        # Three years, 6 months of 30 days: days 1-180, to 28 Nov 2026.
        (date(2023, 6, 1), 0, 180, False),
        # A relapse after 100 days of the illness it continues: 80 more.
        (date(2023, 6, 1), 100, 80, False),
        # Over 25 years (301 months): 22 months, 660 days.
        (date(2000, 1, 1), 0, 660, False),
        # Unknown seniority: the first band, and a later one could keep
        # the 700 days of the episode longer.
        (None, 0, 180, True),
    ],
    ids=["first-band", "relapse", "last-band", "unknown-seniority"],
)
def test_the_comporto_of_one_illness_follows_the_seniority(
    hired: date | None, offset: int, last_kept: int, reach: bool
) -> None:
    """ABI Art. 66 c. 1: 6 to 22 months of one illness by seniority."""
    start = date(2026, 6, 1)
    seniority = (
        None if hired is None else SeniorityFact.since(hired, SenioritySource.PAYSLIP)
    )
    year = _year(
        _episode("now", start, 700),
        rules=_ABI,
        seniority=seniority,
        offset=offset,
        known_from=date(2026, 5, 1),
    )
    kept = date.fromordinal(start.toordinal() + last_kept - 1)
    after = date.fromordinal(kept.toordinal() + 1)
    assert not year.day(offset + last_kept, kept).beyond_comporto
    assert year.day(offset + last_kept + 1, after).beyond_comporto
    assert year.seniority_reach is reach
    assert not year.history_reach


@pytest.mark.parametrize(
    ("window_days", "first", "counted"),
    [(None, date(2027, 3, 11), 2), (365, date(2027, 3, 12), 1)],
    ids=["twelve-months", "365-days"],
)
def test_a_window_may_count_days_back(
    window_days: int | None, first: date, counted: int
) -> None:
    """Studi art. 121: 365 days back from the last sickness event.

    Across 29 February 2028, twelve months ending on 10 March 2028 start on
    11 March 2027 (366 days); 365 days start on 12 March 2027, so a sick day
    on 11 March 2027 drops out.
    """
    window = ComportoWindow(
        seniority_months_from=0,
        window_months=12,
        comporto_days=180,
        window_days=window_days,
    )
    rules = _ANCE.model_copy(update={"comporto_windows": (window,)})
    day = date(2028, 3, 10)
    year = _year(
        _episode("now", day, 1), _episode("before", date(2027, 3, 11), 1), rules=rules
    )

    assert window.first_day(day) == first
    assert year.window_days(window, day) == counted


_TEN_MONTHS = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    comporto_per_illness=True,
    comporto_bands=(
        ComportoBand(seniority_months_from=0, comporto_months=10),
        ComportoBand(seniority_months_from=120, comporto_months=12),
    ),
)
_JANUARY = _episode("january", date(2026, 1, 5), 1)


@pytest.mark.parametrize(
    ("start", "earlier", "relapse_of", "limit"),
    [
        (date(2026, 2, 1), (), None, 303),
        (date(2025, 12, 1), (), None, 304),
        (date(2026, 2, 1), (_JANUARY,), None, 303),
        (date(2026, 2, 1), (_JANUARY,), "january", 304),
    ],
    ids=["february", "over-two-years", "another-illness", "relapse"],
)
def test_the_months_of_each_illness_run_from_its_first_day(
    start: date,
    earlier: tuple[SicknessEpisode, ...],
    relapse_of: str | None,
    limit: int,
) -> None:
    """Ten months from 1 February are 303 days, from 1 December or 5 January 304."""
    episode = _episode("long", start, 400, relapse_of=relapse_of)
    year = _year(episode, *earlier, rules=_TEN_MONTHS)

    past = [year.day(n, start).beyond_comporto for n in (limit, limit + 1)]

    assert year.limit == limit
    assert past == [False, True]


@pytest.mark.parametrize(
    ("ended", "relapse_of", "rules", "unsummed"),
    [
        (date(2025, 6, 1), None, _TEN_MONTHS, False),
        (date(2025, 6, 2), None, _TEN_MONTHS, True),
        (date(2025, 6, 2), "past", _TEN_MONTHS, False),
        (date(2025, 6, 2), None, _RULES, False),
    ],
    ids=["a-year-before", "within-the-year", "relapse", "no-months"],
)
def test_another_illness_of_the_last_twelve_months_is_reported(
    ended: date, relapse_of: str | None, rules: SicknessRules, unsummed: bool
) -> None:
    """The twelve months before 1 June 2026 open on 2 June 2025."""
    past = _episode("past", ended, 1)
    episode = _episode("now", date(2026, 6, 1), 3, relapse_of=relapse_of)

    issues = year_issues(episode, _year(episode, past, rules=rules))

    assert [i.code for i in issues] == ([UNSUMMED] if unsummed else [])
    if unsummed:
        assert issues[0].status is CalculationStatus.PROVISIONAL
        assert issues[0].message == (
            "sickness episode 'now': the CCNL does not state how several illnesses "
            "add up; the run does not add those of the last twelve months"
        )


@pytest.mark.parametrize("days", [303, 304])
def test_an_unknown_seniority_past_the_months_of_the_first_band(days: int) -> None:
    """The second band could keep the job past the 303 days from 1 February."""
    year = _year(_episode("long", date(2026, 2, 1), days), rules=_TEN_MONTHS)

    assert year.seniority_reach is (days > 303)


@pytest.mark.parametrize(("days", "months"), [(None, None), (180, 6)])
def test_a_band_states_days_or_months(days: int | None, months: int | None) -> None:
    """Neither and both are refused."""
    with pytest.raises(ValidationError, match="either comporto_days or"):
        ComportoBand(
            seniority_months_from=0, comporto_days=days, comporto_months=months
        )


@pytest.mark.parametrize(
    ("comporto_days", "window_days", "beyond"),
    [(180, 365, False), (180, None, True), (190, 365, True)],
    ids=["one-number-in-days", "months", "two-numbers"],
)
def test_one_number_over_days_counted_back_is_the_only_test(
    comporto_days: int, window_days: int | None, *, beyond: bool
) -> None:
    """The 181st day of an illness whose window holds one day.

    A CCNL of one number over days counted back (Commercio art. 190) has no
    second limit for the illness alone; one of two numbers keeps both.
    """
    window = ComportoWindow(
        seniority_months_from=0,
        window_months=12,
        comporto_days=comporto_days,
        window_days=window_days,
    )
    rules = _ANCE.model_copy(
        update={"max_duration_days": 180, "comporto_windows": (window,)}
    )
    day = date(2026, 6, 1)
    year = _year(_episode("now", day, 1), rules=rules, offset=180)

    assert year.day(181, day).beyond_comporto is beyond


def _vertical(
    share: str,
    *,
    window_days: int | None = 360,
    rules: SicknessRules = _RULES,
) -> YearTreatment:
    """Treat a January episode of a worker of some months of the year.

    Returns:
        The treatment under a proportional comporto of 180 days, one window.
    """
    window = ComportoWindow(
        seniority_months_from=0,
        window_months=12,
        comporto_days=180,
        window_days=window_days,
    )
    rules = rules.model_copy(
        update={"vertical_window_proportional": True, "comporto_windows": (window,)}
    )
    treatment = _year(_episode("now", date(2026, 1, 5), 2), rules=rules)
    pattern = WorkPattern(months=frozenset(range(1, 13)))
    worker = replace(treatment.worker, work_pattern=pattern, hours_share=Decimal(share))
    return replace(treatment, worker=worker)


@pytest.mark.parametrize("share", ["0", "1.2"])
def test_vertical_hours_outside_the_full_time_range_are_refused(share: str) -> None:
    """No hours, or more than full time, are not a share of a full time."""
    with pytest.raises(InvalidInputError, match="between zero and full-time") as found:
        _ = _vertical(share).vertical_ratio

    assert found.value.field == "Employment.weekly_hours"


def test_vertical_hours_equal_to_full_time_are_accepted() -> None:
    """Twelve months of twelve at a share of 1 is the whole of a full time."""
    assert _vertical("1").vertical_ratio == Decimal(1)


def test_the_window_and_its_limit_follow_the_vertical_share() -> None:
    """Three fifths: 180 x 0.6 = 108 sick days over 360 x 0.6 = 216 days."""
    window = _vertical("0.6").window

    assert window is not None
    assert (window.comporto_days, window.window_days) == (108, 216)


def test_the_comporto_of_one_illness_follows_the_vertical_share() -> None:
    """The 180 days of art. 186 become 180 x 0.6 = 108."""
    assert _vertical("0.6").limit == 108


def test_a_window_in_months_cannot_follow_a_vertical_share() -> None:
    """Without days to count back there is nothing to scale."""
    with pytest.raises(InvalidInputError, match="day-based window") as found:
        _ = _vertical("0.6", window_days=None).window

    assert found.value.field == "SicknessRules.comporto_windows"


@pytest.mark.parametrize(
    ("start", "days"), [(date(2026, 6, 15), 183), (date(2026, 6, 16), 394)]
)
def test_the_longer_window_starts_the_day_after_the_anniversary(
    start: date, days: int
) -> None:
    """Textile retail protocol: 183 days up to five years, 394 above them.

    58 months on 15 April 2026 are 60 on 15 June: an illness that starts that
    day is still within five years, one that starts the next day is above.
    """
    windows = (
        ComportoWindow(seniority_months_from=0, window_months=18, comporto_days=183),
        ComportoWindow(
            seniority_months_from=61,
            window_months=30,
            comporto_days=394,
            seniority_after_months=60,
        ),
    )
    seniority = SeniorityFact(58, date(2026, 4, 15), SenioritySource.EMPLOYER_RECORDS)
    year = _year(
        _episode("now", start, 2),
        rules=_RULES.model_copy(update={"comporto_windows": windows}),
        seniority=seniority,
    )

    assert year.window is not None
    assert year.window.comporto_days == days


@pytest.mark.parametrize(
    ("days", "disabled", "windowed", "beyond"),
    [
        (274, False, True, False),
        (275, False, True, True),
        (364, True, True, False),
        (365, True, True, True),
        (364, True, False, False),
        (365, True, False, True),
    ],
)
def test_a_certified_disability_adds_days_to_each_comporto(
    days: int, disabled: bool, windowed: bool, beyond: bool
) -> None:
    """Nine months of one illness, and of several over 24 months, and 90 days."""
    window = ComportoWindow(
        seniority_months_from=0, window_months=24, comporto_days=274
    )
    rules = _RULES.model_copy(
        update={
            "carenza_by_event": None,
            "comporto_calendar_year": False,
            "comporto_bands": (
                ComportoBand(seniority_months_from=0, comporto_days=274),
            ),
            "comporto_windows": (window,) if windowed else (),
            "disability_extension": DisabilityExtension(
                valid_from=date(2024, 7, 16),
                bands=(DisabilityBand(seniority_months_from=0, extra_days=90),),
                rate=Decimal(0),
            ),
        }
    )
    first = date(2025, 2, 1)
    worker = SicknessWorker(disabled=disabled)
    year = YearTreatment(
        rules, _episode("one", first, 400), (), worker, lambda _i: _ONE
    )
    day = date.fromordinal(first.toordinal() + days - 1)
    assert year.day(days, day).beyond_comporto is beyond
