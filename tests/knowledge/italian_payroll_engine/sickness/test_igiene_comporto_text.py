"""Servizi ambientali, art. 43 (pp. 118-122): how long and how much of a sickness.

- B cc. 1-2: the job is kept for 365 calendar days in the last 1,095; the pay is
  whole for as long (C c. 1).  From 1 January 2025 they end on 31 December.
- B cc. 3-4: up to 120 days in hospital and 300 of a serious illness stay out.
- Apprentices, art. 14 (p. 42): 240 days, and 80 or 200 in hospital.
- G c. 1, in a firm with a yearly rate of 4.7% or more: an event of at most five
  days loses 35.00 from the sixth of the year (the fifth when the days of before
  are more than 13) and 45.00 from the ninth; in proportion for part time; none
  for the events of c. 3, which are not counted either.
- Appendix B (p. 200), the firms of the CCNL of 6 December 2016: past 13 days or
  six events of the year, 45.00 for the first four events of one to six days and
  40.00 for the later ones.

C1 hired in 2014, an impiegato, so the employer pays every day: the three days of
September are 3 x 2278.83 / 26 = 262.95.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    PeriodState,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.igiene_cases import worker
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_PAID = {"sickness"}
_OLD_FIRM = "assoambiente_2016_regime"
_STAFF = worker(category=WorkerCategory.IMPIEGATO)


def _sick(
    number: int, first: date, days: int, *, exempt: bool | None = None
) -> SicknessEpisode:
    return SicknessEpisode(
        f"event-{number}",
        first,
        first + timedelta(days - 1),
        inps_recognized=True,
        short_absence_exempt=exempt,
    )


def _paid(
    episode: SicknessEpisode,
    earlier: tuple[SicknessEpisode, ...] = (),
    *,
    month: int = 9,
    employment: Employment = _STAFF,
    applied: bool = True,
    firm: str | None = None,
) -> Decimal:
    """Return the sick pay of a month of 2026.

    Returns:
        The sum of the sickness items.
    """
    zero = PeriodState.zero()
    choice = {"short_sickness_deductions": "applied"} if applied else {}
    result = regular_period(
        employment=employment,
        month=month,
        events=(episode,),
        employer=EmployerProfile(
            headcount=Headcount(30), options=choice, subsector=firm
        ),
        opening_state=replace(
            zero, accrual=replace(zero.accrual, sickness_episodes=earlier)
        ),
    )
    return sum(
        (
            d.amount or Decimal(0)
            for d in result.decisions
            if d.capability == "sickness"
        ),
        Decimal(0),
    )


def _before(events: int, days: int = 1) -> tuple[SicknessEpisode, ...]:
    return tuple(
        _sick(n, date(2026, 1, 5) + timedelta(14 * n), days) for n in range(events)
    )


@pytest.mark.parametrize(
    ("earlier", "days", "loss"),
    [
        ((4, 1), 3, "0"),
        ((5, 1), 3, "35.00"),
        ((7, 1), 3, "35.00"),
        ((8, 1), 3, "45.00"),
        ((4, 3), 3, "0"),
        ((4, 4), 3, "35.00"),
        ((8, 1), 5, "45.00"),
        ((8, 1), 6, "0"),
    ],
    ids=[
        "fifth",
        "sixth",
        "eighth",
        "ninth",
        "fifth_after_12_days",
        "fifth_after_16_days",
        "five_days",
        "six_days",
    ],
)
def test_the_short_events_of_a_year(
    earlier: tuple[int, int], days: int, loss: str
) -> None:
    """P. 121, G c. 1 a-b: once for each event of at most five days."""
    episode = _sick(99, date(2026, 9, 7), days)
    whole = _paid(episode, _before(*earlier), applied=False)
    assert whole - _paid(episode, _before(*earlier)) == Decimal(loss)


@pytest.mark.parametrize("firm", [None, _OLD_FIRM], ids=["art_43", "appendix_b"])
def test_the_exempt_events_lose_nothing(firm: str | None) -> None:
    """P. 122 G c. 3 and p. 201: serious illness, pregnancy, hospital.

    The ninth event would lose 45.00 in both firms.
    """
    episode = _sick(99, date(2026, 9, 7), 3, exempt=True)
    assert _paid(episode, _before(8), firm=firm) == Decimal("262.95")


def test_the_exempt_events_are_not_counted() -> None:
    """P. 122 G c. 3: five events before, one exempt: the fifth, not the sixth."""
    earlier = (*_before(4), _sick(9, date(2026, 5, 4), 1, exempt=True))
    episode = _sick(99, date(2026, 9, 7), 3)
    assert _paid(episode, earlier) == Decimal("262.95")


@pytest.mark.parametrize(
    ("earlier", "days", "loss"),
    [
        ((5, 1), 3, "0"),
        ((6, 1), 3, "45.00"),
        ((9, 1), 3, "45.00"),
        ((10, 1), 3, "40.00"),
        ((1, 13), 3, "0"),
        ((1, 14), 3, "45.00"),
        ((6, 1), 6, "45.00"),
        ((6, 1), 7, "0"),
    ],
    ids=[
        "sixth",
        "seventh",
        "tenth",
        "eleventh",
        "after_13_days",
        "after_14_days",
        "six_days",
        "seven_days",
    ],
)
def test_the_short_events_of_the_2016_agreement(
    earlier: tuple[int, int], days: int, loss: str
) -> None:
    """P. 200, Appendix B c. 2: after six events or 13 days, four at 45.00."""
    episode, before = _sick(99, date(2026, 9, 7), days), _before(*earlier)
    whole = _paid(episode, before, applied=False, firm=_OLD_FIRM)
    assert whole - _paid(episode, before, firm=_OLD_FIRM) == Decimal(loss)


def test_a_short_event_at_half_the_hours() -> None:
    """P. 121: "da riproporzionare per i lavoratori a tempo parziale", 17.50."""
    half = replace(
        _STAFF,
        weekly_hours=WeeklyHours(Decimal(19)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
    )
    episode = _sick(99, date(2026, 9, 7), 3)
    whole = _paid(episode, _before(5), employment=half, applied=False)
    cut = _paid(episode, _before(5), employment=half)
    assert whole - cut == Decimal("17.50")


@pytest.mark.parametrize(
    ("first", "amount"),
    [
        (date(2025, 1, 1), "0"),
        (date(2025, 1, 2), "84.23"),
        (date(2025, 2, 1), "2189.99"),
    ],
    ids=["ended_in_december", "one_day_left", "the_whole_month"],
)
def test_the_days_the_job_is_kept(first: date, amount: str) -> None:
    """P. 118 B c. 1, January 2026: 2059.93 + 130.06 = 2189.99, a day of 26."""
    episode = SicknessEpisode("long", first, date(2026, 2, 28), inps_recognized=True)
    assert _paid(episode, month=1) == Decimal(amount)


@pytest.mark.parametrize(
    ("first", "paid"),
    [(date(2025, 5, 6), False), (date(2025, 5, 7), True)],
    ids=["240_days_before", "one_day_left"],
)
def test_the_days_of_an_apprentice(first: date, paid: bool) -> None:
    """P. 42: 240 days from 6 May 2025 end on 31 December."""
    contract = Apprentice(months_elapsed=20, hired_on_unemployment_benefit=False)
    learner = worker(
        hired=date(2024, 5, 1),
        contract_type=contract,
        category=WorkerCategory.IMPIEGATO,
    )
    episode = SicknessEpisode("long", first, date(2026, 1, 31), inps_recognized=True)
    assert (_paid(episode, month=1, employment=learner) > 0) is paid


@pytest.mark.parametrize(
    ("earlier", "amount"),
    [(date(2025, 1, 1), "168.46"), (date(2022, 1, 1), "421.16")],
    ids=["within_1095_days", "before_them"],
)
def test_the_days_of_three_years_add_up(earlier: date, amount: str) -> None:
    """P. 118 B c. 2: 363 days of before and 5 in January, two or five paid.

    Five days item by item: 396.14 + 13.41 + 1.99 + 9.62 = 421.16.
    """
    episode = _sick(2, date(2026, 1, 12), 5)
    assert _paid(episode, (_sick(1, earlier, 363),), month=1, applied=False) == Decimal(
        amount
    )


@pytest.mark.parametrize(
    ("first", "stay", "serious", "amount"),
    [
        (date(2024, 9, 3), 130, False, "0"),
        (date(2024, 9, 4), 130, False, "84.23"),
        (date(2024, 3, 7), 310, True, "0"),
        (date(2024, 3, 8), 310, True, "84.23"),
    ],
    ids=["hospital", "hospital_one_day_left", "serious", "serious_one_day_left"],
)
def test_the_days_in_hospital(
    first: date,
    stay: int,
    serious: bool,
    amount: str,
) -> None:
    """Pp. 118-119 B cc. 3-4: 365 + 120 or 300 days end on 31 December 2025."""
    spent = (first + timedelta(9), first + timedelta(8 + stay))
    episode = SicknessEpisode(
        "long",
        first,
        date(2026, 2, 28),
        inps_recognized=True,
        hospital_stays=(spent,),
        serious_illness=serious,
    )
    assert _paid(episode, month=1) == Decimal(amount)


@pytest.mark.parametrize(
    ("first", "stay", "serious", "paid"),
    [
        (date(2025, 2, 15), 90, False, False),
        (date(2025, 2, 16), 90, False, True),
        (date(2024, 10, 18), 210, True, False),
        (date(2024, 10, 19), 210, True, True),
    ],
    ids=["hospital", "hospital_one_day_left", "serious", "serious_one_day_left"],
)
def test_the_days_in_hospital_of_an_apprentice(
    first: date,
    stay: int,
    serious: bool,
    paid: bool,
) -> None:
    """P. 42: 240 + 80 or 200 days end on 31 December 2025."""
    learner = worker(
        hired=date(2024, 5, 1),
        contract_type=Apprentice(
            months_elapsed=20, hired_on_unemployment_benefit=False
        ),
        category=WorkerCategory.IMPIEGATO,
    )
    episode = SicknessEpisode(
        "long",
        first,
        date(2026, 1, 31),
        inps_recognized=True,
        hospital_stays=((first + timedelta(9), first + timedelta(8 + stay)),),
        serious_illness=serious,
    )
    assert (_paid(episode, month=1, employment=learner) > 0) is paid
