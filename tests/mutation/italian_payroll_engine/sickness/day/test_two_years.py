"""A sickness across the new year, or longer than the INPS days of a year.

INPS circ. 145/1993 point 6, 9/1983 point 1, 120/2004 annex 2: at most 180
days of sickness in a calendar year, the unpaid ones counted; one waiting
period and one rate; from the third year only after work.  Every date is
counted by hand: 180 days from 1 May 2025 end on 27 October, from 1 January
2026 on 29 June.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.annual.rules import JobState
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, classify_days
from italian_payroll_engine.sickness.history.models import unbroken_since
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.hourly.rules import (
    HourlyEmployerIntegration,
    HourlySicknessBand,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.integration.tier.models import SicknessTier
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

_ZERO, _ONE = Decimal(0), Decimal(1)
_HALF, _TWO_THIRDS = Decimal("0.50"), Decimal("0.6666")
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[
        SickPayBand(day_from=4, day_to=20, rate=_HALF),
        SickPayBand(day_from=21, day_to=180, rate=_TWO_THIRDS),
    ],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)
_PAID, _UNPAID, _SUSPENDED = JobState.PAID, JobState.UNPAID, JobState.SUSPENDED
#: Full pay for six months of 30 days, then nothing within the comporto.
_SIX_MONTHS = (
    SicknessTier(month_from=1, month_until=7, integration_rate=_ONE),
    SicknessTier(month_from=7, integration_rate=_ZERO),
)


def _rules(
    comporto: int = 900,
    *,
    tiers: tuple[SicknessTier, ...] = (),
    cover: bool = True,
    apprentice: bool = False,
    excluded: bool = False,
) -> SickPayRules:
    ccnl = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        tiers=tiers,
        max_duration_days=comporto,
        apprentices_excluded=excluded,
    )
    return SickPayRules(
        inps=_INPS,
        inps_cover=cover,
        ccnl=ccnl,
        worker=SicknessWorker(apprentice=apprentice),
    )


def _on(
    day: date,
    episode: SicknessEpisode,
    rules: SickPayRules,
    *earlier: SicknessEpisode,
) -> tuple[Decimal, JobState | None]:
    """Read one day.

    Returns:
        The INPS rate of ``day`` and what the restart rests on.
    """
    (segment,) = classify_days(episode, (day, day), SicknessHistory(earlier), rules)
    return segment.inps_rate, segment.restart


_AUTUMN = SicknessEpisode("a", date(2025, 10, 1), date(2027, 3, 31))
_SPRING = SicknessEpisode("a", date(2025, 5, 1), date(2027, 3, 31))


def test_below_180_days_the_new_year_starts_at_once() -> None:
    """92 days of 2025: INPS pays to 29 June 2026, day 272, and no longer."""
    rules = _rules()
    assert _on(date(2025, 12, 31), _AUTUMN, rules) == (_TWO_THIRDS, None)
    assert _on(date(2026, 1, 1), _AUTUMN, rules) == (_TWO_THIRDS, None)
    assert _on(date(2026, 6, 29), _AUTUMN, rules) == (_TWO_THIRDS, None)
    assert _on(date(2026, 6, 30), _AUTUMN, rules) == (_ZERO, None)


def test_the_waiting_period_and_the_rate_do_not_start_again() -> None:
    """From 21 December 2025: 1 January is day 12, 10 January day 21."""
    episode = SicknessEpisode("a", date(2025, 12, 21), date(2026, 1, 31))
    segments = classify_days(
        episode, (date(2026, 1, 1), date(2026, 1, 31)), SicknessHistory(), _rules()
    )
    assert [(s.first, s.inps_rate) for s in segments] == [
        (date(2026, 1, 1), _HALF),
        (date(2026, 1, 10), _TWO_THIRDS),
    ]


def test_above_180_days_a_paid_job_starts_again() -> None:
    """27 October is day 180 of 2025; the employer pays: 180 days more."""
    rules = _rules()
    assert _on(date(2025, 10, 27), _SPRING, rules) == (_TWO_THIRDS, None)
    assert _on(date(2025, 10, 28), _SPRING, rules) == (_ZERO, None)
    assert _on(date(2025, 12, 31), _SPRING, rules) == (_ZERO, None)
    assert _on(date(2026, 1, 1), _SPRING, rules) == (_TWO_THIRDS, _PAID)
    assert _on(date(2026, 6, 29), _SPRING, rules) == (_TWO_THIRDS, _PAID)
    assert _on(date(2026, 6, 30), _SPRING, rules) == (_ZERO, None)


def test_a_comporto_ended_before_the_new_year_stops_inps() -> None:
    """240 days end on 26 December 2025: suspended on 1 January."""
    rules = _rules(240)
    assert _on(date(2026, 1, 1), _SPRING, rules) == (_ZERO, _SUSPENDED)
    assert _on(date(2026, 3, 1), _SPRING, rules) == (_ZERO, _SUSPENDED)


def test_a_comporto_ending_in_the_new_year_does_not_stop_inps() -> None:
    """246 days end on 1 January 2026, a paid day: the restart stands."""
    rules = _rules(246)
    assert _on(date(2026, 1, 1), _SPRING, rules) == (_TWO_THIRDS, _PAID)
    assert _on(date(2026, 1, 2), _SPRING, rules) == (_TWO_THIRDS, _PAID)
    assert _on(date(2026, 1, 1), _SPRING, _rules(245)) == (_ZERO, _SUSPENDED)


def test_a_comporto_ended_with_days_left_does_not_stop_inps() -> None:
    """60 days end in November 2025, INPS had paid 92: automatic restart."""
    assert _on(date(2026, 1, 1), _AUTUMN, _rules(60)) == (_TWO_THIRDS, None)


def test_a_job_without_pay_starts_again_and_says_so() -> None:
    """Six months paid, then nothing within the comporto."""
    rules = _rules(tiers=_SIX_MONTHS)
    assert _on(date(2026, 1, 1), _SPRING, rules) == (_TWO_THIRDS, _UNPAID)
    assert _on(date(2026, 2, 1), _SPRING, rules) == (_TWO_THIRDS, _UNPAID)


@pytest.mark.parametrize(
    ("apprentice", "excluded", "state"),
    [(True, True, _UNPAID), (True, False, _PAID), (False, True, _PAID)],
)
def test_an_apprentice_left_out_of_the_top_up_has_no_pay(
    apprentice: bool, excluded: bool, state: JobState
) -> None:
    """A CCNL that leaves the apprentices out bears nothing for them."""
    rules = _rules(apprentice=apprentice, excluded=excluded)
    assert _on(date(2026, 1, 1), _SPRING, rules) == (_TWO_THIRDS, state)


@pytest.mark.parametrize(("band", "state"), [((181, 366), _PAID), ((21, 181), _UNPAID)])
def test_the_hourly_pay_of_an_operaio_edile_is_a_pay(
    band: tuple[int, int], state: JobState
) -> None:
    """ANCE art. 26: 0.5495 of the hour from day 181, 1 January being day 246."""
    hourly = HourlyEmployerIntegration(
        weekly_days=6,
        standard_weekly_hours=Decimal(40),
        waiting_days=3,
        day_bands=(
            HourlySicknessBand(
                day_from=band[0], day_until=band[1], coefficient=Decimal("0.5495")
            ),
        ),
    )
    rules = _rules()
    ccnl = rules.ccnl.model_copy(
        update={
            "full_pay_integration_rate": _ZERO,
            "hourly_employer_integration": hourly,
        }
    )
    assert _on(date(2026, 1, 1), _SPRING, replace(rules, ccnl=ccnl)) == (
        _TWO_THIRDS,
        state,
    )


def test_without_inps_cover_nothing_restarts() -> None:
    """INPS does not pay the worker: no share and no notice."""
    assert _on(date(2026, 1, 1), _SPRING, _rules(cover=False)) == (_ZERO, None)


@pytest.mark.parametrize(
    ("first", "state"), [(date(2025, 7, 5), None), (date(2025, 7, 4), _PAID)]
)
def test_the_last_day_of_the_year_can_be_the_180th(
    first: date, state: JobState | None
) -> None:
    """From 5 July 180 days end on 31 December: nothing ran out before it."""
    episode = SicknessEpisode("a", first, date(2026, 1, 31))
    assert _on(date(2026, 1, 1), episode, _rules()) == (_TWO_THIRDS, state)


def test_two_illnesses_of_a_year_share_the_180_days() -> None:
    """100 days to 10 April and 80 from 1 May: 19 July is the last paid day."""
    first = SicknessEpisode("a", date(2026, 1, 1), date(2026, 4, 10))
    second = SicknessEpisode("b", date(2026, 5, 1), date(2026, 8, 31))
    assert _on(date(2026, 7, 19), second, _rules(), first) == (_TWO_THIRDS, None)
    assert _on(date(2026, 7, 20), second, _rules(), first) == (_ZERO, None)


def test_a_new_illness_over_the_new_year_after_the_days_ran_out() -> None:
    """Circ. 178/1985: earlier illnesses use the days too.

    180 days to 29 June 2025, a new illness from 30 December: 1 January is its
    third day, unpaid, and the days from 2 January rest on the job.
    """
    first = SicknessEpisode("a", date(2025, 1, 1), date(2025, 6, 29))
    second = SicknessEpisode("b", date(2025, 12, 30), date(2026, 1, 31))
    rules = _rules()
    (day,) = classify_days(
        second, (date(2026, 1, 1),) * 2, SicknessHistory((first,)), rules
    )
    assert (day.kind, day.restart) == (SickDayKind.CARENZA, None)
    assert _on(date(2026, 1, 2), second, rules, first) == (_HALF, _PAID)


def test_the_third_year_needs_work_in_between() -> None:
    """Nothing in 2027 for a sickness of 2025; a new one has its days."""
    rules = _rules(2000)
    assert _on(date(2027, 1, 1), _AUTUMN, rules) == (_ZERO, None)
    assert _on(date(2027, 3, 1), _AUTUMN, rules) == (_ZERO, None)
    later = SicknessEpisode("b", date(2027, 4, 2), date(2027, 5, 31))
    assert _on(date(2027, 5, 1), later, rules, _AUTUMN) == (_TWO_THIRDS, None)
    next_day = SicknessEpisode("b", date(2027, 4, 1), date(2027, 5, 31))
    assert _on(date(2027, 5, 1), next_day, rules, _AUTUMN) == (_ZERO, None)


def test_a_sickness_goes_on_through_the_episodes_next_to_it() -> None:
    """Three episodes without a day between; a fourth stands apart."""
    chain = [
        SicknessEpisode("x", date(2025, 8, 1), date(2025, 9, 29)),
        SicknessEpisode("a", date(2025, 10, 1), date(2025, 10, 31)),
        SicknessEpisode("b", date(2025, 11, 1), date(2025, 12, 31)),
    ]
    last = SicknessEpisode("c", date(2026, 1, 1), date(2026, 1, 9))
    assert unbroken_since(last, SicknessHistory(tuple(chain))) == date(2025, 10, 1)
    assert unbroken_since(last, SicknessHistory()) == date(2026, 1, 1)
