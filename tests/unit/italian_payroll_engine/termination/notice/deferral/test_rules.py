"""A dismissal notice may not start in sickness or ferie: FIAVET art. 190 c. 4."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.deferral.rules import (
    deferral_absences,
    deferred,
    ferie_span,
    notice_spans,
)
from italian_payroll_engine.termination.notice.rules import notice_period
from italian_payroll_engine.termination.notice.workdays.rules import period_of

_WORK = load_ccnl("agenzie-viaggio-fiavet").work_rules
assert _WORK is not None
assert _WORK.notice is not None
_RULES = _WORK.notice
_BAND = NoticeBand(levels=("4",), causes=(TerminationCause.DISMISSAL,), days=20)


def _ferie(day: date, quantity: str) -> LeaveTakenEvent:
    return LeaveTakenEvent(day, LeaveBucket.FERIE, Decimal(quantity))


@pytest.mark.parametrize(
    ("week", "quantity", "last"),
    [
        (None, "6", date(2026, 3, 14)),  # Monday 9 to Saturday 14
        (6, "7", date(2026, 3, 16)),  # Sunday 15 skipped
        (5, "6", date(2026, 3, 16)),  # Saturday and Sunday skipped
    ],
)
def test_ferie_run_on_the_working_days_of_the_week(
    week: int | None, quantity: str, last: date
) -> None:
    """Six or five days a week, Sundays out."""
    assert ferie_span(_ferie(date(2026, 3, 9), quantity), week, None) == (
        date(2026, 3, 9),
        last,
    )


def test_ferie_skip_the_national_holidays() -> None:
    """1 May 2026, a Friday, is no day of ferie."""
    national = bundled_repository().load_national_holidays()
    assert ferie_span(_ferie(date(2026, 4, 30), "2"), 6, national) == (
        date(2026, 4, 30),
        date(2026, 5, 2),
    )


def _period(day: date) -> Any:  # noqa: ANN401
    return period_of(_BAND, day, _RULES.starts, None, None, ())


def test_a_start_in_an_absence_moves_past_it() -> None:
    """Act of 10 March, sick 12 to 20 March: the notice starts on 1 April.

    FIAVET starts the notice on the next 1st or 16th: the first after the
    20th is 1 April, and the 20 days run from there.
    """
    plain = deferred(_period, date(2026, 3, 10), ())
    moved = deferred(
        _period, date(2026, 3, 10), ((date(2026, 3, 12), date(2026, 3, 20)),)
    )
    assert plain.first_day == date(2026, 3, 16)
    assert moved == _period(date(2026, 3, 20))
    assert moved.first_day == date(2026, 4, 1)


def test_chained_absences_move_it_again() -> None:
    """The second absence covers the new start too."""
    absences = (
        (date(2026, 3, 12), date(2026, 3, 20)),
        (date(2026, 3, 30), date(2026, 4, 3)),
    )
    assert deferred(_period, date(2026, 3, 10), absences).first_day == date(2026, 4, 16)


def test_absences_out_of_order_still_move_it() -> None:
    """The later absence listed first is found after the first move."""
    absences = (
        (date(2026, 3, 30), date(2026, 4, 3)),
        (date(2026, 3, 12), date(2026, 3, 20)),
    )
    assert deferred(_period, date(2026, 3, 10), absences).first_day == date(2026, 4, 16)


@pytest.mark.parametrize(
    ("absence", "first"),
    [
        ((date(2026, 3, 16), date(2026, 3, 20)), date(2026, 4, 1)),
        ((date(2026, 3, 12), date(2026, 3, 16)), date(2026, 4, 1)),
        ((date(2026, 3, 12), date(2026, 3, 15)), date(2026, 3, 16)),
        ((date(2026, 3, 17), date(2026, 3, 20)), date(2026, 3, 16)),
    ],
)
def test_the_start_moves_only_when_it_falls_in_the_absence(
    absence: tuple[date, date], first: date
) -> None:
    """An absence starting or ending on the 16th covers it; one around it not."""
    assert deferred(_period, date(2026, 3, 10), (absence,)).first_day == first


def test_an_absence_after_the_start_does_not_move_it() -> None:
    """No interruption once the notice runs."""
    late = ((date(2026, 3, 20), date(2026, 3, 25)),)
    assert deferred(_period, date(2026, 3, 10), late) == _period(date(2026, 3, 10))


def _ctx(
    events: tuple[object, ...],
    episodes: tuple[object, ...] = (),
    week: int | None = None,
    ferie: tuple[tuple[date, date], ...] = (),
    injuries: tuple[tuple[date, date], ...] = (),
) -> Any:  # noqa: ANN401
    accrual = SimpleNamespace(
        sickness_episodes=episodes, ferie_spans=ferie, injury_spans=injuries
    )
    return SimpleNamespace(
        opening=SimpleNamespace(accrual=accrual),
        request=SimpleNamespace(
            events=events,
            full_time_week_days=week,
            period_id=SimpleNamespace(year=2026, month=3),
        ),
        repo=bundled_repository(),
    )


def test_the_absences_of_a_ccnl_that_defers() -> None:
    """Sickness of the state and of the run, injuries and ferie, sorted."""
    stored = SicknessEpisode("old", date(2026, 2, 2), date(2026, 2, 5))
    sick = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 4))
    injury = WorkInjuryEvent(date(2026, 1, 12), date(2026, 1, 14))
    ferie = _ferie(date(2026, 3, 9), "2")
    rol = LeaveTakenEvent(date(2026, 3, 23), LeaveBucket.ROL, Decimal(8))
    found = deferral_absences(_ctx((sick, injury, ferie, rol), (stored,)), _RULES)
    assert found == (
        (date(2026, 1, 12), date(2026, 1, 14)),
        (date(2026, 2, 2), date(2026, 2, 5)),
        (date(2026, 3, 2), date(2026, 3, 4)),
        (date(2026, 3, 9), date(2026, 3, 10)),
    )


def test_the_ferie_of_the_run_follow_its_week_and_the_holidays() -> None:
    """Three days from Thursday 30 April on a five-day week end on 5 May.

    30 April, then Monday 4 and Tuesday 5 May: 1 May is a holiday and the
    weekend is out.
    """
    ferie = _ferie(date(2026, 4, 30), "3")
    assert deferral_absences(_ctx((ferie,), week=5), _RULES) == (
        (date(2026, 4, 30), date(2026, 5, 5)),
    )


def test_no_absence_for_a_ccnl_that_does_not_defer() -> None:
    """Without the clause, or without a notice, nothing is deferred."""
    sick = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 4))
    plain = _RULES.model_copy(update={"start_deferred_on_dismissal": False})
    assert deferral_absences(_ctx((sick,)), plain) == ()
    assert deferral_absences(_ctx((sick,)), None) == ()
    assert notice_period(_BAND, date(2026, 3, 10)).first_day == date(2026, 3, 11)


def test_the_absences_of_the_closed_runs_count_for_a_year() -> None:
    """The ferie and injuries the state keeps defer the notice of a later run.

    March 1, 2026 less 366 days is February 28, 2025, included in both
    lists. The spans of the run join those of the state only once.
    """
    stale = (date(2025, 2, 24), date(2025, 2, 27))
    oldest_ferie = (date(2025, 2, 25), date(2025, 2, 28))
    oldest_injury = (date(2025, 2, 26), date(2025, 2, 28))
    kept = (date(2026, 2, 16), date(2026, 2, 17))
    injury = (date(2026, 2, 2), date(2026, 2, 4))
    ferie = _ferie(date(2026, 2, 16), "2")
    ctx = _ctx(
        (ferie,),
        ferie=(stale, oldest_ferie, kept),
        injuries=(stale, oldest_injury, injury),
    )

    assert notice_spans(ctx) == ((oldest_ferie, kept), (oldest_injury, injury))
    assert deferral_absences(ctx, _RULES) == (oldest_ferie, oldest_injury, injury, kept)
