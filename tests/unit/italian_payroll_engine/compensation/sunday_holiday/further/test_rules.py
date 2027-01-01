"""The days a CCNL pays once more: former festivities and holidays in sickness.

Portieri art. 79 c. 4 and nota a verbale.  In 2026 S. Giuseppe is Thursday 19
March, the Ascension Thursday 14 May, Corpus Domini Thursday 4 June, SS.
Pietro e Paolo Monday 29 June; 2 June is a Tuesday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.calendar.holiday.models import (
    NationalHoliday,
    NationalHolidays,
)
from italian_payroll_engine.compensation.sunday_holiday.further.rules import (
    FORMER_DAY_PAID,
    ferie_dates,
    former_day_issue,
    further_days,
)
from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.events import AbsenceEvent, LeaveTakenEvent, SicknessEpisode
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_JOSEPH = ("03-19", date(2026, 3, 19))
_CORPUS = ("corpus_domini", date(2026, 6, 4))
_PETER = ("06-29", date(2026, 6, 29))
_REPUBLIC = ("06-02", date(2026, 6, 2))
_FORMER = ("03-19", "ascension", "corpus_domini", "06-29")
_EIGHT, _NONE = Decimal(8), Decimal(0)


def _clause(**changes: object) -> SundayHolidayPay:
    return SundayHolidayPay.model_validate({
        "holidays": ("04-25", "06-02", "patron"),
        "on_rest_day": True,
        "provenance": RuleProvenance(status=ProvenanceStatus.ASSUMED),
        **changes,
    })


_NAMED = _clause(former_days=_FORMER, permit_on_request=_FORMER)
_SICK_PAID = _clause(paid_in_sickness=True)


def _ctx(
    month: int,
    *events: object,
    clause: SundayHolidayPay = _NAMED,
    calendar: NationalHolidays | None = None,
    patron: str | None = None,
    **request: object,
) -> RunContext:
    repo = SimpleNamespace(
        load_national_holidays=lambda: calendar or load_national_holidays()
    )
    fields = {
        "period_id": SimpleNamespace(year=2026, month=month),
        "events": events,
        "employer": SimpleNamespace(
            patron_saint_day=patron,
            subsector=None,
            legacy_section_applicable=None,
            options={},
        ),
        "employment_period": None,
        "work_pattern": None,
        "full_time_week_days": None,
        "weekly_rest_day": Weekday.SUNDAY,
        "weekly_rest_days": None,
        "holidays_as_permit": (),
        "level_code": "A3",
        "roles": frozenset(),
        **request,
    }
    rules = SimpleNamespace(sunday_holidays=clause)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(**fields),
            repo=repo,
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    work_rules=rules,
                    parameters=SimpleNamespace(employer_options={}),
                )
            ),
        ),
    )


def _further(ctx: RunContext) -> list[tuple[str, date]]:
    return further_days(ctx, ctx.contract.ccnl.work_rules.sunday_holidays)  # type: ignore[union-attr]


def test_ferie_holiday_is_paid_only_inside_the_span_and_once() -> None:
    """The rest, a different bucket and a later holiday add no duplicate."""
    clause = _clause(holidays=("easter_monday", "04-25"), paid_in_ferie=True)
    crossing = _ferie(date(2026, 4, 3), "3")
    assert _further(_ctx(4, crossing, clause=clause)) == [
        ("easter_monday", date(2026, 4, 6))
    ]
    assert _further(_ctx(4, crossing, crossing, clause=clause)) == [
        ("easter_monday", date(2026, 4, 6))
    ]
    assert _further(_ctx(4, _ferie(date(2026, 4, 7), "1"), clause=clause)) == []
    assert (
        _further(
            _ctx(
                4,
                LeaveTakenEvent(date(2026, 4, 3), LeaveBucket.ROL, Decimal(2)),
                clause=clause,
            )
        )
        == []
    )
    assert _further(_ctx(3, crossing, clause=clause)) == []
    assert (
        _further(
            _ctx(4, crossing, clause=_clause(holidays=("04-25",), paid_in_ferie=True))
        )
        == []
    )
    assert (
        _further(_ctx(4, crossing, clause=clause, weekly_rest_day=Weekday.MONDAY)) == []
    )
    assert (
        _further(
            _ctx(
                4,
                crossing,
                clause=clause,
                employment_period=SimpleNamespace(
                    started_on=date(2026, 4, 7), ended_on=None
                ),
            )
        )
        == []
    )


def test_a_holiday_in_ferie_follows_the_five_or_six_day_week() -> None:
    """Two days from Good Friday reach Easter Monday only on a five-day week."""
    clause = _clause(holidays=("easter_monday",), paid_in_ferie=True)
    leave = _ferie(date(2026, 4, 3), "2")
    assert _further(_ctx(4, leave, clause=clause, full_time_week_days=5)) == [
        ("easter_monday", date(2026, 4, 6))
    ]
    assert _further(_ctx(4, leave, clause=clause, full_time_week_days=6)) == []


def _sick(first: date, last: date) -> SicknessEpisode:
    return SicknessEpisode("s", first, last)


def _ferie(on: date, days: str) -> LeaveTakenEvent:
    return LeaveTakenEvent(on, LeaveBucket.FERIE, Decimal(days))


@pytest.mark.parametrize(
    ("month", "found"),
    [
        (2, []),
        (3, [_JOSEPH]),
        (4, []),
        (5, [("ascension", date(2026, 5, 14))]),
        (6, [_CORPUS, _PETER]),
    ],
)
def test_the_former_festivities_of_the_month(
    month: int, found: list[tuple[str, date]]
) -> None:
    """Each one served in its own month."""
    assert _further(_ctx(month)) == found


def test_a_clause_without_the_days_pays_none() -> None:
    """No clause, and a clause that names neither."""
    assert further_days(_ctx(6), None) == []
    silent = _ctx(6, _sick(date(2026, 6, 1), date(2026, 6, 30)), clause=_clause())
    assert _further(silent) == []
    assert former_day_issue(_ctx(6), None, "x") is None
    assert former_day_issue(silent, _clause(), "x") is None


@pytest.mark.parametrize(
    ("event", "found"),
    [
        (_sick(date(2026, 6, 4), date(2026, 6, 4)), [_PETER]),
        (_sick(date(2026, 6, 5), date(2026, 6, 28)), [_CORPUS, _PETER]),
        (_sick(date(2026, 5, 20), date(2026, 7, 3)), []),
        (_ferie(date(2026, 6, 3), "1"), [_CORPUS, _PETER]),
        (_ferie(date(2026, 6, 3), "2"), [_PETER]),
        (_ferie(date(2026, 6, 3), "1.5"), [_PETER]),
        (
            LeaveTakenEvent(date(2026, 6, 4), LeaveBucket.ROL, Decimal(8)),
            [_CORPUS, _PETER],
        ),
    ],
)
def test_a_day_away_is_not_served(event: object, found: list[tuple[str, date]]) -> None:
    """Sickness and ferie take the day; an hour of permit does not."""
    assert _further(_ctx(6, event)) == found


def test_a_whole_unpaid_day_is_not_served() -> None:
    """The dates of the unpaid absence are away."""
    away = AbsenceEvent(date(2026, 6, 29), Decimal(8), working_days=1)
    assert _further(_ctx(6, away)) == [_CORPUS]


@pytest.mark.parametrize(
    ("changes", "found"),
    [
        ({"patron": "06-29"}, [_CORPUS]),
        ({"patron": "06-24"}, [_CORPUS, _PETER]),
        ({"weekly_rest_day": Weekday.MONDAY}, [_CORPUS]),
        ({"weekly_rest_day": Weekday.THURSDAY}, [_PETER]),
        ({"weekly_rest_days": frozenset({_CORPUS[1]})}, [_PETER]),
        (
            {
                "employment_period": SimpleNamespace(
                    started_on=date(2026, 6, 5), ended_on=None
                )
            },
            [_PETER],
        ),
        (
            {"work_pattern": SimpleNamespace(weekday_hours=None)},
            [_CORPUS, _PETER],
        ),
        (
            {
                "work_pattern": SimpleNamespace(
                    weekday_hours=(_NONE, *(_EIGHT,) * 5, _NONE)
                )
            },
            [_CORPUS],
        ),
    ],
)
def test_the_days_the_worker_does_not_work(
    changes: dict[str, object], found: list[tuple[str, date]]
) -> None:
    """The patron saint, the rest, the employment and the week of the worker."""
    assert _further(_ctx(6, **changes)) == found  # type: ignore[arg-type]


@pytest.mark.parametrize(("week", "paid"), [(None, True), (6, True), (5, False)])
def test_the_saturday_of_a_week_of_five_days(week: int | None, paid: bool) -> None:
    """20 June 2026 is a Saturday: free on a week of five days."""
    clause = _clause(former_days=("06-20",))
    ctx = _ctx(6, clause=clause, full_time_week_days=week)
    assert _further(ctx) == ([("06-20", date(2026, 6, 20))] if paid else [])
    friday = _ctx(6, clause=_clause(former_days=("06-19",)), full_time_week_days=week)
    assert _further(friday) == [("06-19", date(2026, 6, 19))]


@pytest.mark.parametrize("on", [date(2026, 6, 1), date(2026, 6, 30)])
def test_the_ends_of_the_month_are_in_it(on: date) -> None:
    """Its first and its last day."""
    code = on.strftime("%m-%d")
    assert _further(_ctx(6, clause=_clause(former_days=(code,)))) == [(code, on)]


@pytest.mark.parametrize(
    ("first", "last", "changes", "found"),
    [
        (date(2026, 6, 2), date(2026, 6, 2), {}, [_REPUBLIC]),
        (date(2026, 5, 25), date(2026, 6, 10), {}, [_REPUBLIC]),
        (date(2026, 6, 3), date(2026, 6, 10), {}, []),
        (
            date(2026, 6, 1),
            date(2026, 6, 30),
            {"weekly_rest_day": Weekday.TUESDAY},
            [],
        ),
        (
            date(2026, 6, 1),
            date(2026, 6, 30),
            {"patron": "06-24"},
            [_REPUBLIC, ("patron", date(2026, 6, 24))],
        ),
        (
            date(2026, 6, 1),
            date(2026, 6, 30),
            {
                "employment_period": SimpleNamespace(
                    started_on=date(2026, 6, 3), ended_on=None
                )
            },
            [],
        ),
    ],
)
def test_a_holiday_in_a_sickness_is_paid_once_more(
    first: date,
    last: date,
    changes: dict[str, object],
    found: list[tuple[str, date]],
) -> None:
    """Not the one on the weekly rest, which the clause already pays."""
    ctx = _ctx(6, _sick(first, last), clause=_SICK_PAID, **changes)  # type: ignore[arg-type]
    assert _further(ctx) == found


def test_a_holiday_the_clause_does_not_list_is_not_paid() -> None:
    """Only the holidays of the CCNL."""
    clause = _clause(paid_in_sickness=True, holidays=("04-25",))
    ctx = _ctx(6, _sick(date(2026, 6, 1), date(2026, 6, 3)), clause=clause)
    assert _further(ctx) == []


def test_two_holidays_of_one_day_are_paid_once() -> None:
    """The patron saint on 2 June: "la stessa giornata di retribuzione"."""
    ctx = _ctx(
        6,
        _sick(date(2026, 6, 1), date(2026, 6, 3)),
        clause=_SICK_PAID,
        patron="06-02",
    )
    assert [day for _, day in _further(ctx)] == [date(2026, 6, 2)]


def test_both_clauses_together() -> None:
    """The holiday in the sickness first, then the days served."""
    clause = _clause(paid_in_sickness=True, former_days=_FORMER)
    ctx = _ctx(6, _sick(date(2026, 6, 1), date(2026, 6, 10)), clause=clause)
    assert _further(ctx) == [_REPUBLIC, _PETER]


def test_a_holiday_not_yet_in_force_is_no_day() -> None:
    """A holiday from a later year has no date."""
    later = NationalHoliday(
        day="06-02",
        name="x",
        valid_from=date(2027, 1, 1),
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )
    calendar = load_national_holidays().model_copy(update={"holidays": (later,)})
    ctx = _ctx(
        6,
        _sick(date(2026, 6, 1), date(2026, 6, 3)),
        clause=_SICK_PAID,
        calendar=calendar,
    )
    assert _further(ctx) == []


def test_the_ferie_skip_the_sundays_and_the_holidays() -> None:
    """Three days from Saturday 30 May: 30 May, 1 June, 3 June."""
    other_leave = LeaveTakenEvent(date(2026, 5, 29), LeaveBucket.ROL, Decimal(1))
    found = ferie_dates(
        [other_leave, _ferie(date(2026, 5, 30), "3"), "x"], load_national_holidays()
    )
    assert found == {date(2026, 5, 30), date(2026, 6, 1), date(2026, 6, 3)}


def test_the_notice_names_the_days_not_taken_as_rest() -> None:
    """It does not block, and stops when each day has its rest."""
    found = former_day_issue(_ctx(6), _NAMED, "sunday")
    assert found is not None
    assert (found.code, found.capability, found.blocks) == (
        FORMER_DAY_PAID,
        "sunday",
        False,
    )
    assert (found.status, found.cause) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
    )
    assert found.message == (
        "the CCNL pays a further day to who serves on 2026-06-04 (corpus_domini), "
        "2026-06-29 (06-29), no longer a holiday of the law: the day is taken as "
        "served; state its code in PeriodFacts.holidays_as_permit when a rest day "
        "is given in its place"
    )
    one = _ctx(6, holidays_as_permit=("06-29",))
    left = former_day_issue(one, _NAMED, "sunday")
    assert left is not None
    assert "corpus_domini" in left.message
    assert "2026-06-29" not in left.message
    both = _ctx(6, holidays_as_permit=("06-29", "corpus_domini"))
    assert former_day_issue(both, _NAMED, "sunday") is None
    assert former_day_issue(_ctx(7), _NAMED, "sunday") is None


def test_former_days_on_request_require_work_on_that_date() -> None:
    """Work on 4 June makes Corpus Domini payable; 29 June remains unclaimed."""
    clause = _clause(former_days=_FORMER, former_days_on_request=True)
    worked = HolidayWorkEvent(_CORPUS[1], hours=_EIGHT)
    ctx = _ctx(6, worked, clause=clause)
    assert _further(ctx) == [_CORPUS]
    assert former_day_issue(ctx, clause, "sunday") is None


@pytest.mark.parametrize("consume", [True, False])
def test_holidays_at_both_month_edges_and_in_sickness(*, consume: bool) -> None:
    """Three days from 1 June reach 4 June only when holidays extend leave."""
    dates = (1, 2, 4, 15, 30)
    calendar = load_national_holidays().model_copy(
        update={
            "holidays": tuple(
                NationalHoliday(
                    day=f"06-{day:02d}", name="Holiday", provenance=_NAMED.provenance
                )
                for day in dates
            )
        }
    )
    clause = _clause(
        holidays=tuple(f"06-{day:02d}" for day in dates),
        paid_in_ferie=True,
        paid_in_sickness=True,
        ferie_holidays_consume_days=consume,
    )
    ctx = _ctx(
        6,
        _sick(date(2026, 6, 15), date(2026, 6, 15)),
        _ferie(date(2026, 6, 1), "3"),
        _ferie(date(2026, 6, 30), "1"),
        clause=clause,
        calendar=calendar,
    )
    paid = (1, 2, 15, 30) if consume else (1, 2, 4, 15, 30)
    assert sorted(_further(ctx)) == [
        (f"06-{day:02d}", date(2026, 6, day)) for day in paid
    ]


def test_a_former_day_on_the_first_of_next_month_is_not_paid() -> None:
    """A 1 July former holiday does not belong to June's payroll."""
    assert _further(_ctx(6, clause=_clause(former_days=("07-01",)))) == []
