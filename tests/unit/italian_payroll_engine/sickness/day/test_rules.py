"""Classification of sick days: waiting period, INPS bands, CCNL tiers.

INPS rules of the tests: waiting period of three days, 50% on days 4-20,
66.66% from day 21, at most 180 sick days per calendar year.  Every
expected segment is read off the calendar by hand.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    SickDaySegment,
    classify_days,
)
from italian_payroll_engine.sickness.day.unit.rules import segment_units
from italian_payroll_engine.sickness.event.rules import illnesses_in_year
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.integration.tier.models import SicknessTier
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.term.rules import DailyQuota

_HALF = Decimal("0.50")
_TWO_THIRDS = Decimal("0.6666")
_ONE = Decimal(1)
_ZERO = Decimal(0)
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[
        SickPayBand(day_from=4, day_to=20, rate=_HALF),
        SickPayBand(day_from=21, day_to=180, rate=_TWO_THIRDS),
    ],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)
_FULL = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)


def _rules(ccnl: SicknessRules = _FULL, *, cover: bool | None = True) -> SickPayRules:
    return SickPayRules(inps=_INPS, inps_cover=cover, ccnl=ccnl)


def _shape(
    segments: tuple[SickDaySegment, ...],
) -> list[tuple[date, date, SickDayKind, Decimal, Decimal]]:
    return [(s.first, s.last, s.kind, s.inps_rate, s.worker_rate) for s in segments]


def _episode(
    episode_id: str, first: date, last: date, relapse_of: str | None = None
) -> SicknessEpisode:
    return SicknessEpisode(episode_id, first, last, relapse_of)


def test_days_of_a_later_month_continue_the_episode_index() -> None:
    """From Friday 20 February, 1 March is day 10 and 12 March day 21."""
    episode = _episode("a", date(2026, 2, 20), date(2026, 3, 13))
    segments = classify_days(
        episode, (date(2026, 3, 1), date(2026, 3, 13)), SicknessHistory(), _rules()
    )
    assert _shape(segments) == [
        (date(2026, 3, 1), date(2026, 3, 11), SickDayKind.INDEMNIFIED, _HALF, _ONE),
        (
            date(2026, 3, 12),
            date(2026, 3, 13),
            SickDayKind.INDEMNIFIED,
            _TWO_THIRDS,
            _ONE,
        ),
    ]
    assert [s.first_index for s in segments] == [10, 21]
    assert segments[1].employer_rate == Decimal("0.3334")


@pytest.mark.parametrize(
    ("relapse", "serious", "excluded", "ordinary", "cover", "denied", "rate"),
    [
        (None, False, False, False, True, None, _ZERO),
        ("b", False, False, False, True, None, _ONE),
        (None, True, False, False, True, None, _ONE),
        (None, False, True, False, True, None, _ONE),
        (None, False, False, True, True, None, _ONE),
        (None, False, False, False, False, None, _ONE),
        (None, False, False, False, True, False, _ONE),
    ],
)
def test_only_two_illnesses_receive_integration_after_the_annual_cap(
    relapse: str | None,
    serious: bool,
    excluded: bool,
    ordinary: bool,
    cover: bool,
    denied: bool | None,
    rate: Decimal,
) -> None:
    """The known 176 earlier days leave four days, including 30 June."""
    june = date(2026, 6, 30)
    july = date(2026, 7, 1)
    episode = SicknessEpisode(
        "c",
        date(2026, 6, 27),
        july,
        relapse_of=relapse,
        serious_illness=serious,
        inps_recognized=denied,
        excluded_comporto_days=(july,) if excluded else None,
    )
    earlier = (
        _episode("work-injury:record", date(2026, 1, 1), date(2026, 1, 1)),
        _episode("a", date(2026, 1, 1), date(2026, 3, 30)),
        _episode("b", date(2026, 4, 1), date(2026, 6, 26)),
    )
    clause = (
        _FULL if ordinary else _FULL.model_copy(update={"post_inps_max_episodes": 2})
    )
    last, after = (
        classify_days(
            episode, (june, july), SicknessHistory(earlier), _rules(clause, cover=cover)
        )
        if cover and denied is not False
        else (
            None,
            classify_days(
                episode,
                (july, july),
                SicknessHistory(earlier),
                _rules(clause, cover=cover),
            )[0],
        )
    )
    if last is not None:
        assert last.first == last.last == june
        assert last.inps_rate == (_TWO_THIRDS if relapse else _HALF)
        assert last.worker_rate == _ONE
    assert after.first == after.last == july
    assert after.inps_rate == _ZERO
    assert after.employer_rate == rate


def test_aggregate_days_seed_the_year_once_without_creating_illnesses() -> None:
    """177 total earlier days puts the fourth illness day past the INPS cap."""
    first = date(2026, 6, 28)
    july = date(2026, 7, 1)
    episode = SicknessEpisode("s", first, july, prior_inps_days_in_year=177)
    clause = _FULL.model_copy(update={"post_inps_max_episodes": 2})
    previous = SicknessHistory((_episode("a", date(2026, 1, 1), date(2026, 1, 1)),))
    (past,) = classify_days(episode, (july, july), previous, _rules(clause))
    assert (past.first_index, past.inps_rate, past.worker_rate) == (4, _ZERO, _ONE)
    (on_cap,) = classify_days(
        replace(episode, prior_inps_days_in_year=176),
        (july, july),
        previous,
        _rules(clause),
    )
    assert (on_cap.inps_rate, on_cap.employer_rate) == (_HALF, _HALF)
    (unconfigured,) = classify_days(episode, (july, july), previous, _rules())
    assert unconfigured.inps_rate == _HALF
    denied = replace(episode, prior_inps_days_in_year=180, inps_recognized=False)
    (past_and_denied,) = classify_days(denied, (july, july), previous, _rules(clause))
    assert (past_and_denied.inps_rate, past_and_denied.worker_rate) == (_ZERO, _ZERO)


@pytest.mark.parametrize(
    ("certified", "favourable", "relapse", "rate"),
    [
        (2, True, None, _ONE),
        (1, True, None, _ZERO),
        (0, True, None, _ZERO),
        (2, False, None, _ZERO),
        (1, True, "therapy", _ONE),
        (2, True, "therapy", _ONE),
    ],
)
def test_only_illnesses_with_ordinary_days_use_the_episode_slots(
    certified: int,
    favourable: bool,
    relapse: str | None,
    rate: Decimal,
) -> None:
    """One ordinary day is enough to count, but an entire therapy spell isn't."""
    first, last = date(2026, 2, 1), date(2026, 2, 2)
    day = date(2026, 3, 10)
    earlier = SicknessHistory((
        _episode("ordinary", date(2026, 1, 1), date(2026, 1, 3)),
        SicknessEpisode(
            "therapy", first, last, excluded_comporto_days=(first, last)[:certified]
        ),
    ))
    episode = SicknessEpisode(
        "next", day, day, relapse_of=relapse, prior_inps_days_in_year=180
    )
    clause = _FULL.model_copy(
        update={
            "post_inps_max_episodes": 2,
            "post_inps_therapy_only_exempt": favourable,
        }
    )
    (segment,) = classify_days(episode, (day, day), earlier, _rules(clause))
    assert (segment.inps_rate, segment.employer_rate) == (_ZERO, rate)


def test_episode_count_uses_only_dates_through_the_day_in_this_year() -> None:
    """Neither December certification nor tomorrow's can excuse January 2."""
    dec, jan, ordinary, future = (
        date(2025, 12, 31),
        *(date(2026, 1, n) for n in (1, 2, 3)),
    )
    spell = SicknessEpisode(
        "spell", dec, future, excluded_comporto_days=(dec, jan, future)
    )
    assert illnesses_in_year(spell, (), jan, therapy_only_exempt=True) == 0
    assert illnesses_in_year(spell, (), ordinary, therapy_only_exempt=True) == 1
    assert illnesses_in_year(spell, (), future, therapy_only_exempt=True) == 1


@pytest.mark.parametrize(
    ("dates", "certified_only", "serious", "expected"),
    [
        (None, True, True, (_ONE, _ZERO, _ZERO)),
        ((), True, True, (_ONE, _ZERO, _ZERO)),
        ((date(2026, 3, 11),), True, True, (_ONE, _ONE, _ZERO)),
        ((date(2026, 3, 11),), True, None, (_ONE, _ONE, _ZERO)),
        (None, False, True, (_ONE, _ONE, _ONE)),
        (None, False, False, (_ONE, _ZERO, _ZERO)),
    ],
)
def test_only_certified_therapy_days_override_the_post_inps_limit_when_required(
    dates: tuple[date, ...] | None,
    certified_only: bool,
    serious: bool | None,
    expected: tuple[Decimal, Decimal, Decimal],
) -> None:
    """The third illness earns day 180, and only its certified days after it."""
    first, last = date(2026, 3, 10), date(2026, 3, 12)
    earlier = SicknessHistory((
        _episode("a", date(2026, 1, 1), date(2026, 1, 4)),
        _episode("b", date(2026, 2, 1), date(2026, 2, 4)),
    ))
    episode = SicknessEpisode(
        "third",
        first,
        last,
        prior_inps_days_in_year=179,
        serious_illness=serious,
        excluded_comporto_days=dates,
        hospital_stays=((first, last),),
    )
    clause = _FULL.model_copy(
        update={
            "post_inps_max_episodes": 2,
            "post_inps_certified_days_only": certified_only,
        }
    )
    segments = classify_days(episode, (first, last), earlier, _rules(clause))
    assert (
        tuple(
            next(
                segment.employer_rate
                for segment in segments
                if segment.first <= day <= segment.last
            )
            for day in (first, date(2026, 3, 11), last)
        )
        == expected
    )


def test_first_days_are_the_waiting_period() -> None:
    """Days 1-3 are carenza, integrated at the CCNL carenza rate."""
    rules = SicknessRules(
        carenza_integration_rate=_HALF, full_pay_integration_rate=_ONE
    )
    episode = _episode("a", date(2026, 3, 9), date(2026, 3, 13))
    segments = classify_days(
        episode, (date(2026, 3, 9), date(2026, 3, 13)), SicknessHistory(), _rules(rules)
    )
    assert _shape(segments) == [
        (date(2026, 3, 9), date(2026, 3, 11), SickDayKind.CARENZA, _ZERO, _HALF),
        (date(2026, 3, 12), date(2026, 3, 13), SickDayKind.INDEMNIFIED, _HALF, _ONE),
    ]


def test_a_relapse_has_no_new_waiting_period() -> None:
    """After ten days of the episode it continues, 9 March is day 11."""
    history = SicknessHistory((_episode("a", date(2026, 2, 2), date(2026, 2, 11)),))
    relapse = _episode("b", date(2026, 3, 9), date(2026, 3, 13), relapse_of="a")
    segments = classify_days(
        relapse, (date(2026, 3, 9), date(2026, 3, 13)), history, _rules()
    )
    assert _shape(segments) == [
        (date(2026, 3, 9), date(2026, 3, 13), SickDayKind.INDEMNIFIED, _HALF, _ONE)
    ]
    assert segments[0].first_index == 11


def test_inps_stops_at_its_annual_maximum() -> None:
    """A 180-day episode leaves INPS no day of the year, the carenza counted.

    1 January - 29 June 2026 is 180 days.  The new episode of 10 July has
    carenza on 10-12 July, then the employer pays the whole CCNL target.
    """
    history = SicknessHistory((_episode("a", date(2026, 1, 1), date(2026, 6, 29)),))
    episode = _episode("b", date(2026, 7, 10), date(2026, 7, 20))
    segments = classify_days(
        episode, (date(2026, 7, 10), date(2026, 7, 20)), history, _rules()
    )
    assert _shape(segments) == [
        (date(2026, 7, 10), date(2026, 7, 12), SickDayKind.CARENZA, _ZERO, _ONE),
        (date(2026, 7, 13), date(2026, 7, 20), SickDayKind.INDEMNIFIED, _ZERO, _ONE),
    ]


def test_tier_threshold_within_a_month_splits_the_days() -> None:
    """Month 10 of an episode from 1 January starts on day 271, 28 September."""
    tiered = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        tiers=(
            SicknessTier(month_from=1, month_until=10, integration_rate=_ONE),
            SicknessTier(
                month_from=10, month_until=13, integration_rate=Decimal("0.9")
            ),
            SicknessTier(month_from=13, integration_rate=_HALF),
        ),
        max_duration_days=540,
    )
    episode = _episode("a", date(2026, 1, 1), date(2026, 12, 31))
    segments = classify_days(
        episode,
        (date(2026, 9, 26), date(2026, 9, 30)),
        SicknessHistory(),
        _rules(tiered, cover=False),
    )
    assert _shape(segments) == [
        (date(2026, 9, 26), date(2026, 9, 27), SickDayKind.INDEMNIFIED, _ZERO, _ONE),
        (
            date(2026, 9, 28),
            date(2026, 9, 30),
            SickDayKind.INDEMNIFIED,
            _ZERO,
            Decimal("0.9"),
        ),
    ]


def test_days_past_the_comporto_are_set_apart() -> None:
    """With a 180-day comporto from 1 January, 30 June is day 181."""
    episode = _episode("a", date(2026, 1, 1), date(2026, 7, 31))
    segments = classify_days(
        episode, (date(2026, 6, 28), date(2026, 6, 30)), SicknessHistory(), _rules()
    )
    assert _shape(segments) == [
        (
            date(2026, 6, 28),
            date(2026, 6, 29),
            SickDayKind.INDEMNIFIED,
            _TWO_THIRDS,
            _ONE,
        ),
        (
            date(2026, 6, 30),
            date(2026, 6, 30),
            SickDayKind.BEYOND_COMPORTO,
            _ZERO,
            _ZERO,
        ),
    ]


def test_inps_still_pays_past_a_comporto_shorter_than_its_days() -> None:
    """A 60-day comporto from 1 January: 2 March is day 61, INPS 66.66% alone.

    Art. 2110 c.c.: the comporto ends the CCNL pay and the protection of the
    job; INPS pays by its own days, 180 a year.
    """
    short = _FULL.model_copy(update={"max_duration_days": 60})
    episode = _episode("a", date(2026, 1, 1), date(2026, 3, 31))
    segments = classify_days(
        episode, (date(2026, 3, 1), date(2026, 3, 2)), SicknessHistory(), _rules(short)
    )

    assert _shape(segments) == [
        (
            date(2026, 3, 1),
            date(2026, 3, 1),
            SickDayKind.INDEMNIFIED,
            _TWO_THIRDS,
            _ONE,
        ),
        (
            date(2026, 3, 2),
            date(2026, 3, 2),
            SickDayKind.BEYOND_COMPORTO,
            _TWO_THIRDS,
            _TWO_THIRDS,
        ),
    ]


def test_without_cover_the_ccnl_target_applies() -> None:
    """Unknown cover pays no INPS share; a CCNL without integration pays INPS."""
    episode = _episode("a", date(2026, 3, 9), date(2026, 3, 13))
    span = (date(2026, 3, 12), date(2026, 3, 12))
    unknown = classify_days(episode, span, SicknessHistory(), _rules(cover=None))
    bare = SicknessRules(
        carenza_integration_rate=_ZERO, full_pay_integration_rate=_ZERO
    )
    inps_only = classify_days(episode, span, SicknessHistory(), _rules(bare))
    assert (unknown[0].inps_rate, unknown[0].worker_rate) == (_ZERO, _ONE)
    assert (inps_only[0].inps_rate, inps_only[0].worker_rate) == (_HALF, _HALF)


@pytest.mark.parametrize(
    ("method", "spans", "divisor", "hours", "expected"),
    [
        (
            DailyDivisorMethod.BY_26,
            (
                (date(2026, 1, 1), date(2026, 1, 20)),
                (date(2026, 1, 21), date(2026, 1, 31)),
            ),
            Decimal(26),
            None,
            (Decimal(17), Decimal(9)),
        ),
        (
            DailyDivisorMethod.BY_30,
            ((date(2026, 2, 16), date(2026, 2, 28)),),
            Decimal(30),
            None,
            (Decimal(15),),
        ),
        (
            DailyDivisorMethod.BY_HOURLY,
            ((date(2026, 3, 9), date(2026, 3, 15)),),
            Decimal(173),
            Decimal(8),
            (Decimal(40),),
        ),
        (
            DailyDivisorMethod.BY_22,
            ((date(2026, 3, 9), date(2026, 3, 15)),),
            Decimal(22),
            None,
            (Decimal(5),),
        ),
        (
            DailyDivisorMethod.BY_MONTH_HOURS,
            ((date(2026, 3, 9), date(2026, 3, 15)),),
            Decimal(22),
            None,
            (Decimal(5),),
        ),
    ],
)
def test_units_follow_the_ccnl_divisor(
    method: DailyDivisorMethod,
    spans: tuple[tuple[date, date], ...],
    divisor: Decimal,
    hours: Decimal | None,
    expected: tuple[Decimal, ...],
) -> None:
    """January 2026 has 27 Mondays to Saturdays: the month is capped at 26.

    16-28 February runs to day 30 of the commercial month: 15 days; 9-15
    March is five weekdays of eight hours, or five of the 22 working days
    of March.
    """
    segments = tuple(
        SickDaySegment(first, last, 1, SickDayKind.INDEMNIFIED, _ZERO, _ONE)
        for first, last in spans
    )
    assert segment_units(segments, DailyQuota(method, divisor, hours)) == expected


def test_no_segment_has_no_unit() -> None:
    """An empty classification is worth nothing."""
    assert segment_units((), DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))) == ()


def test_the_units_leave_out_the_rest_of_the_worker() -> None:
    """9-14 March and Sunday 15, rest on Monday: Tuesday to Saturday, and one."""
    segments = tuple(
        SickDaySegment(first, last, 1, SickDayKind.INDEMNIFIED, _ZERO, _ONE)
        for first, last in (
            (date(2026, 3, 9), date(2026, 3, 14)),
            (date(2026, 3, 15), date(2026, 3, 15)),
        )
    )
    quota = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), rest_day=0)
    assert segment_units(segments, quota) == (Decimal(5), Decimal(1))


def test_an_employer_share_adds_to_the_inps_rate() -> None:
    """Pubblici esercizi art. 250: 28% over the INPS indemnity, none without it.

    From Monday 2 March: days 1-3 carenza at the full pay, days 4-20 INPS
    50% + 28% = 78%, day 21 on 66.66% + 28% = 94.66%, for an illness INPS
    recognizes; without the recognition, the INPS rate alone.
    """
    share = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ZERO,
        employer_share=Decimal("0.28"),
    )
    unknown = _episode("a", date(2026, 3, 2), date(2026, 3, 23))
    episode = replace(unknown, inps_recognized=True)
    span = (date(2026, 3, 2), date(2026, 3, 23))
    segments = classify_days(episode, span, SicknessHistory(), _rules(share))
    assert [(s.kind, s.worker_rate) for s in segments] == [
        (SickDayKind.CARENZA, _ONE),
        (SickDayKind.INDEMNIFIED, Decimal("0.78")),
        (SickDayKind.INDEMNIFIED, Decimal("0.9466")),
    ]
    uncovered = classify_days(
        episode, span, SicknessHistory(), _rules(share, cover=False)
    )
    assert {s.worker_rate for s in uncovered if s.kind is SickDayKind.INDEMNIFIED} == {
        _ZERO
    }
    unrecognized = classify_days(unknown, span, SicknessHistory(), _rules(share))
    assert [s.worker_rate for s in unrecognized] == [
        _ONE,
        Decimal("0.50"),
        Decimal("0.6666"),
    ]


_APPRENTICE = SicknessRules(
    carenza_integration_rate=Decimal("0.6"),
    full_pay_integration_rate=_ZERO,
    comporto_calendar_year=True,
    hospital_employer_share=Decimal("0.6"),
    after_probation=True,
)
_SIXTY = Decimal("0.6")


def _apprentice(probation_until: date | None = None) -> SickPayRules:
    worker = SicknessWorker(probation_until=probation_until)
    return SickPayRules(inps=_INPS, inps_cover=True, ccnl=_APPRENTICE, worker=worker)


def test_a_hospital_stay_adds_its_share_to_the_inps_rate() -> None:
    """Commercio Art. 54: 60% on top of INPS in the stay, carenza at 60%.

    Sick 2-9 March, in hospital 5-7 March: carenza 2-4, then 50% + 60% on
    5-7 and the INPS 50% alone on 8-9.
    """
    episode = SicknessEpisode(
        "a",
        date(2026, 3, 2),
        date(2026, 3, 9),
        hospital_stays=((date(2026, 3, 5), date(2026, 3, 7)),),
    )
    segments = classify_days(
        episode, (date(2026, 3, 2), date(2026, 3, 9)), SicknessHistory(), _apprentice()
    )
    assert _shape(segments) == [
        (date(2026, 3, 2), date(2026, 3, 4), SickDayKind.CARENZA, _ZERO, _SIXTY),
        (
            date(2026, 3, 5),
            date(2026, 3, 7),
            SickDayKind.INDEMNIFIED,
            _HALF,
            _HALF + _SIXTY,
        ),
        (date(2026, 3, 8), date(2026, 3, 9), SickDayKind.INDEMNIFIED, _HALF, _HALF),
    ]
    assert [s.ccnl_rate for s in segments] == [None, None, _ZERO]


def test_the_probation_leaves_the_inps_share_alone() -> None:
    """Probation to 5 March: no carenza and no hospital share before 6 March."""
    episode = SicknessEpisode(
        "a",
        date(2026, 3, 2),
        date(2026, 3, 7),
        hospital_stays=((date(2026, 3, 2), date(2026, 3, 7)),),
    )
    segments = classify_days(
        episode,
        (date(2026, 3, 2), date(2026, 3, 7)),
        SicknessHistory(),
        _apprentice(date(2026, 3, 5)),
    )
    assert _shape(segments) == [
        (date(2026, 3, 2), date(2026, 3, 4), SickDayKind.CARENZA, _ZERO, _ZERO),
        (date(2026, 3, 5), date(2026, 3, 5), SickDayKind.INDEMNIFIED, _HALF, _HALF),
        (
            date(2026, 3, 6),
            date(2026, 3, 7),
            SickDayKind.INDEMNIFIED,
            _HALF,
            _HALF + _SIXTY,
        ),
    ]
    assert [s.ccnl_rate for s in segments] == [None, _ZERO, None]


def test_no_carenza_and_no_stay_share_past_the_comporto() -> None:
    """180 sick days of the year: a new hospital stay is past the comporto.

    The carenza of 10-12 July is unpaid, INPS has no days left for 13-14 July
    and the stay adds no share.
    """
    history = SicknessHistory((
        SicknessEpisode("a", date(2026, 1, 1), date(2026, 6, 29)),
    ))
    episode = SicknessEpisode(
        "b",
        date(2026, 7, 10),
        date(2026, 7, 14),
        hospital_stays=((date(2026, 7, 10), date(2026, 7, 14)),),
    )
    segments = classify_days(
        episode, (date(2026, 7, 10), date(2026, 7, 14)), history, _apprentice()
    )
    assert [(s.kind, s.worker_rate) for s in segments] == [
        (SickDayKind.CARENZA, _ZERO),
        (SickDayKind.BEYOND_COMPORTO, _ZERO),
    ]


def test_a_reduced_rate_of_the_integration_adds_to_the_inps_share() -> None:
    """Esercizi cinematografici art. 64: '50% della integrazione datoriale'.

    From 1 February (day 32) the tier rate is 0.5 of the gap between INPS
    and the full pay: 0.6666 + 0.5 x (1 - 0.6666) = 0.8333; as a share of
    the pay it would be the INPS 0.6666 alone.
    """
    half = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        tiers=(
            SicknessTier(month_from=1, month_until=2, integration_rate=_ONE),
            SicknessTier(month_from=2, integration_rate=_HALF),
        ),
        max_duration_days=360,
        rate_of_integration=True,
    )
    episode = _episode("a", date(2026, 1, 1), date(2026, 2, 28))
    span = (date(2026, 2, 2), date(2026, 2, 6))
    of_integration = classify_days(episode, span, SicknessHistory(), _rules(half))
    of_pay = classify_days(
        episode,
        span,
        SicknessHistory(),
        _rules(half.model_copy(update={"rate_of_integration": False})),
    )
    assert [s.worker_rate for s in of_integration] == [Decimal("0.8333")]
    assert [s.worker_rate for s in of_pay] == [_TWO_THIRDS]
