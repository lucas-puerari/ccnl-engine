"""The rate of a day by its number in the calendar year (ANASTE art. 62)."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.event.models import YearBandPay
from italian_payroll_engine.sickness.event.rules import event_unsure, on_event_base
from italian_payroll_engine.sickness.event.year.rules import band_rate
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_PAY = YearBandPay(
    first_days=20, first_rate=Decimal("0.90"), waiting_days=21, year_days=180
)
_RULES = SicknessRules(
    carenza_integration_rate=Decimal(1),
    full_pay_integration_rate=Decimal(1),
    max_duration_days=1096,
    event_pay=_PAY,
)
_STAY = ((date(2026, 10, 6), date(2026, 10, 7)),)


def _ill(first: date, days: int = 5, **facts: object) -> SicknessEpisode:
    last = first + timedelta(days=days - 1)
    return SicknessEpisode(f"S{first}", first, last, **facts)  # type: ignore[arg-type]


def _rates(
    episode: SicknessEpisode, *earlier: SicknessEpisode, at: tuple[int, ...]
) -> list[str]:
    """Return the rates of the days ``at`` of ``episode``, no relapse.

    Returns:
        A rate for each of ``at``.
    """
    found = _treatment(episode, *earlier)
    days = ((n, episode.started_on + timedelta(days=n - 1)) for n in at)
    return [str(band_rate(found, _PAY, n, day)) for n, day in days]


def _treatment(episode: SicknessEpisode, *earlier: SicknessEpisode) -> YearTreatment:
    return YearTreatment(
        _RULES, episode, earlier, SicknessWorker(), lambda _: Decimal(1)
    )


_NOW = date(2026, 10, 5)
#: Seven illnesses of three days, 21 waiting days.
_SHORT = tuple(_ill(date(2026, n, 9), 3) for n in range(2, 9))


def test_the_first_twenty_days_of_the_year_are_at_ninety_per_cent() -> None:
    """In one illness, or with the days of another of the year."""
    assert _rates(_ill(_NOW, 30), at=(1, 20, 21)) == ["0.90", "0.90", "1"]
    before = _ill(date(2026, 2, 9), 10)
    assert _rates(_ill(_NOW, 30), before, at=(1, 10, 11)) == ["0.90", "0.90", "1"]


def test_the_waiting_day_has_the_rate_of_the_day() -> None:
    """Both figures of the day."""
    day = _treatment(_ill(_NOW)).day(2, date(2026, 10, 6))

    assert (day.rate, day.carenza_rate) == (Decimal("0.90"), Decimal("0.90"))


def test_the_days_start_again_on_the_first_of_january() -> None:
    """31 December 2025 is out of the year, 1 January is in."""
    before = _ill(date(2025, 12, 12), 21)

    assert _rates(_ill(_NOW, 30), before, at=(19, 20)) == ["0.90", "1"]


def test_the_twenty_second_waiting_day_is_not_paid() -> None:
    """The fourth day is INPS's: past the twenty days it has the whole pay."""
    assert _rates(_ill(_NOW), *_SHORT, at=(1, 3, 4)) == ["0", "0", "1"]
    assert _rates(_ill(_NOW), *_SHORT[1:], at=(1, 3, 4)) == ["0.90", "1", "1"]


def test_a_waiting_day_of_the_year_before_is_not_of_the_year() -> None:
    """31 December, 1 and 2 January: two of the 21."""
    over = _ill(date(2025, 12, 31), 3)

    assert _rates(_ill(_NOW), over, *_SHORT[1:], at=(1, 2)) == ["1", "0"]


def test_a_short_illness_has_the_waiting_days_it_lasts() -> None:
    """One day of February in place of three: two are left."""
    one = _ill(date(2026, 2, 9), 1)

    assert _rates(_ill(_NOW), one, *_SHORT[1:], at=(1, 2, 3)) == ["0.90", "1", "0"]


def test_a_relapse_has_the_waiting_days_left() -> None:
    """After an illness of one day, two; after one of three, none."""
    one = _ill(date(2026, 2, 9), 1)
    relapse = _ill(date(2026, 2, 12), 5, relapse_of=one.episode_id)
    again = _ill(date(2026, 9, 12), 5, relapse_of=_SHORT[-1].episode_id)

    assert _rates(_ill(_NOW), one, relapse, *_SHORT[1:], at=(1,)) == ["0"]
    assert _rates(_ill(_NOW), again, *_SHORT[1:], at=(1, 3)) == ["1", "1"]


@pytest.mark.parametrize(
    ("facts", "rates"),
    [
        ({"serious_illness": True}, ["1", "1", "1", "1"]),
        ({"short_absence_exempt": True}, ["1", "1", "1", "1"]),
        ({"hospital_stays": _STAY}, ["0.90", "1", "1", "1"]),
        (
            {"excluded_comporto_days": (date(2026, 10, 6),)},
            ["0.90", "1", "0.90", "0.90"],
        ),
    ],
    ids=["serious", "stated", "stay", "day-hospital"],
)
def test_an_exempt_day_is_whole(facts: dict[str, object], rates: list[str]) -> None:
    """A stay from its first day, with the days after it; a therapy its day."""
    assert _rates(_ill(_NOW, 5, **facts), at=(1, 2, 3, 5)) == rates


def test_the_exempt_waiting_days_are_out_of_the_twenty_one() -> None:
    """They are paid past them and leave room; their days are of the twenty."""
    serious = _ill(date(2026, 9, 9), 3, serious_illness=True)

    assert _rates(_ill(_NOW, serious_illness=True), *_SHORT, at=(1,)) == ["1"]
    assert _rates(_ill(_NOW), serious, *_SHORT[1:], at=(1, 3)) == ["1", "1"]


def test_what_inps_does_not_pay_is_not_topped_up() -> None:
    """The 181st sick day of the year; a waiting day is paid all the same."""
    long = _ill(date(2026, 1, 1), 179)

    assert _rates(_ill(_NOW), long, at=(1, 3, 4)) == ["1", "1", "0"]
    assert _rates(_ill(date(2026, 1, 1), 200), at=(180, 181)) == ["1", "0"]
    serious = _ill(date(2026, 1, 1), 200, serious_illness=True)
    assert _rates(serious, at=(180, 181)) == ["1", "0"]


def test_an_illness_with_nothing_stated_is_an_ordinary_one() -> None:
    """No notice asks for the exemption, and the rates have no other base."""
    treatment = _treatment(_ill(_NOW))

    assert not event_unsure(treatment, _PAY)
    assert not treatment.exemption_reach
    assert on_event_base(_RULES, None) is _RULES
    assert _RULES.counts_the_year
