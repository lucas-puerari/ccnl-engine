"""The average piecework profit of a sickness, an injury and a maternity.

Federmeccanica, text signed on 29 July 2026, Section four, Title VI: art. 2 (p. 160)
and art. 1 (p. 156) top the pay up to the "normale trattamento economico complessivo
netto che avrebbe percepito se avesse lavorato", at "intera retribuzione globale" and
then at 80%; art. 4 (p. 162) gives the maternity "l'intera retribuzione globale".
Confapi, 2017 text, arts. 55, 54 and 57 (pp. 138, 133 and 140): the same words but
for the injury, whose verb was left out in print ("se avesse lavorato"), and
half of it after the first months.  The average is the one of the ferie (p. 124; p.
106), "del trimestre immediatamente precedente".

By hand, 1.50 euro an hour, March 2026 and a week of 40 hours: five days, Monday to
Friday, are the 40 hours the worker would have worked, 60.00, not 259.50 x 5 / 26 =
49.90 as the fixed pay.  A whole month is 173 hours, 259.50, whatever its working days
(176 hours in March, 160 in February); at 80% 207.60; a part-timer of 20 hours of 40
has 129.75.  Half pay under the INPS indemnity adds nothing.  The TFR base takes the
whole average (art. 2120 c. 3 c.c.), in the compulsory paternity and the
gender-violence leave too, which the law pays on another base.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    OvertimeEvent,
    PaternityLeaveEvent,
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2020, 1, 1)
_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_LEVELS = {"metalmeccanico-federmeccanica": "C3", "metalmeccanico-confapi": "5"}
_UNKNOWN = "piecework_hourly_average_unknown"
_SICK_WEEK = SicknessEpisode("a", _WEEK[0], _WEEK[4], has_dependants=True)
_LONG = SicknessEpisode("a", date(2025, 9, 1), _LAST, has_dependants=True)


def _run(
    ccnl: str,
    *events: WorkEvent,
    month: int = 3,
    average: str | None = None,
    roles: frozenset[str] | None = frozenset({"cottimista"}),
    opening: PeriodState | None = None,
    **employment: Any,  # noqa: ANN401
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            opening_state=opening or PeriodState.zero(),
            employment=Employment(**{
                "ccnl_id": ccnl,
                "level_code": _LEVELS.get(ccnl, "4"),
                "category": WorkerCategory.OPERAIO,
                "roles": roles,
                "contract_type": Permanent(),
                "employment_period": EmploymentPeriod(_HIRED, None),
                "seniority": SeniorityFact.since(
                    _HIRED, SenioritySource.EMPLOYER_RECORDS
                ),
                "pension_fund": NoPensionFund(),
                **employment,
            }),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=events,
                piecework_hourly_average=None if average is None else Decimal(average),
            ),
        )
    )


def _paid(result: PeriodResult) -> Decimal:
    """Return what the events pay less what they deduct.

    Returns:
        The sum of the items of the events.
    """
    return sum(
        (
            -i.amount if i.kind == "absence_deduction" else i.amount
            for i in result.pay_items
            if "_evt" in i.item_id
        ),
        Decimal(0),
    )


def _base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


def _codes(result: PeriodResult) -> list[bool]:
    return [i.blocks for i in result.issues if i.code == _UNKNOWN]


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
@pytest.mark.parametrize(
    ("event", "pay", "base"),
    [
        (SicknessEpisode("a", _FIRST, _LAST, has_dependants=True), "259.50", "259.50"),
        (_SICK_WEEK, "60.00", "60.00"),
        (WorkInjuryEvent(date(2026, 2, 27), _LAST), "259.50", "259.50"),
        (MaternityLeaveEvent(_FIRST, _LAST), "259.50", "259.50"),
        (MaternityLeaveEvent(_WEEK[0], _WEEK[4]), "60.00", "60.00"),
        (PaternityLeaveEvent(_WEEK), "0", "60.00"),
        (GenderViolenceLeaveEvent(_WEEK), "0", "60.00"),
    ],
    ids=[
        "sickness-month",
        "sickness-week",
        "injury-month",
        "maternity-month",
        "maternity-week",
        "paternity",
        "violence",
    ],
)
def test_the_average_is_in_the_pay_and_in_the_tfr(
    ccnl: str, event: WorkEvent, pay: str, base: str
) -> None:
    """The amounts by hand over the same run with a zero average."""
    held, none = _run(ccnl, event, average="1.50"), _run(ccnl, event, average="0")

    assert _paid(held) - _paid(none) == Decimal(pay)
    assert _base(held) - _base(none) == Decimal(base)
    assert not _codes(held)
    assert not _codes(none)


@pytest.mark.parametrize(
    ("ccnl", "pay"),
    [
        ("metalmeccanico-federmeccanica", "207.60"),
        ("metalmeccanico-confapi", "0"),
    ],
)
def test_the_average_follows_the_rate_of_the_band(ccnl: str, pay: str) -> None:
    """The seventh month, at 80% or at half pay; the TFR base takes it whole."""
    held, none = _run(ccnl, _LONG, average="1.50"), _run(ccnl, _LONG, average="0")

    assert _paid(held) - _paid(none) == Decimal(pay)
    assert _base(held) - _base(none) == Decimal("259.50")


_FEW = (1, 8), (1, 20), (2, 10), (2, 20)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("before", "pay"), [(3, "23.76"), (4, "18.00")], ids=["fourth", "fifth"]
)
def test_the_first_days_of_a_short_illness_are_reduced(before: int, pay: str) -> None:
    """P. 160: 24 hours, 36.00, at 66% in the fourth illness, 50% from the fifth."""
    zero = PeriodState.zero()
    earlier = tuple(
        SicknessEpisode(
            f"e{month}-{day}",
            date(2026, month, day),
            date(2026, month, day + 1),
            has_dependants=True,
            short_absence_exempt=False,
        )
        for month, day in _FEW[:before]
    )
    state = replace(zero, accrual=replace(zero.accrual, sickness_episodes=earlier))
    illness = SicknessEpisode(
        "a", _WEEK[0], _WEEK[2], has_dependants=True, short_absence_exempt=False
    )
    ccnl = "metalmeccanico-federmeccanica"
    held = _run(ccnl, illness, average="1.50", opening=state)
    none = _run(ccnl, illness, average="0", opening=state)

    assert _paid(held) - _paid(none) == Decimal(pay)
    assert _base(held) - _base(none) == Decimal("36.00")


@pytest.mark.census("metalmeccanico-confapi")
@pytest.mark.parametrize(
    ("first", "pay"),
    [(date(2026, 3, 2), "0"), (date(2026, 2, 16), "30.00")],
    ids=["first-ten-days", "later-days"],
)
def test_a_missed_check_takes_the_average_of_the_employer(
    first: date, pay: str
) -> None:
    """Nothing for ten days, then half: 60.00 x 50% from 2 to 6 March."""
    illness = SicknessEpisode(
        "a", first, _WEEK[4], has_dependants=True, missed_check_on=_WEEK[0]
    )
    ccnl = "metalmeccanico-confapi"
    held = _run(ccnl, illness, average="1.50")
    none = _run(ccnl, illness, average="0")

    assert _paid(held) - _paid(none) == Decimal(pay)
    assert _base(held) - _base(none) == Decimal("60.00")


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
@pytest.mark.parametrize(
    ("taken", "pay"),
    [("0", "0"), ("87", "24.00"), ("87.5", "30.00"), ("90", "60.00")],
    ids=["inps", "crossing", "half-day", "employer"],
)
def test_the_violence_leave_the_employer_pays_holds_the_average(
    ccnl: str, taken: str, pay: str
) -> None:
    """INPS pays 90 days on the fixed items; the days after them are "retribuiti".

    Five days from the 88th: two of the employer, 24.00; from the middle of the 88th
    two and a half, 30.00; from the 91st all five, 60.00.  The TFR base has 60.00.
    """
    leave = GenderViolenceLeaveEvent(_WEEK, days_taken_before=Decimal(taken))
    held, none = _run(ccnl, leave, average="1.50"), _run(ccnl, leave, average="0")

    assert _paid(held) - _paid(none) == Decimal(pay)
    assert _base(held) - _base(none) == Decimal("60.00")


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
@pytest.mark.parametrize(
    ("average", "base"), [("0", "0"), ("1.50", "259.50")], ids=["none", "average"]
)
def test_past_the_comporto_the_tfr_follows_the_fixed_pay(
    ccnl: str, average: str, base: str
) -> None:
    """Nobody pays the month; the base keeps the fixed pay, and the average with it."""
    ill = SicknessEpisode("a", date(2024, 6, 1), _LAST, has_dependants=True)
    fixed = _run(ccnl, average="0")
    held = _run(ccnl, ill, average=average)

    assert _base(held) - _base(fixed) == Decimal(base)
    assert _paid(held) == -fixed.period_gross


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
def test_a_part_timer_has_the_average_of_the_own_hours(ccnl: str) -> None:
    """Twenty hours of forty: 129.75."""
    month = MaternityLeaveEvent(_FIRST, _LAST)
    hours: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    held = _run(ccnl, month, average="1.50", **hours)

    assert _paid(held) - _paid(_run(ccnl, month, average="0", **hours)) == Decimal(
        "129.75"
    )


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_a_holiday_is_paid_whole_in_the_reduced_band() -> None:
    """1-10 April 2026 at 80%: Easter Monday 12.00, 56 hours x 1.50 x 80% = 67.20.

    P. 124: a holiday of point b) in a sickness paid with a reduced pay is brought to
    "l'intera retribuzione globale"; the TFR base has the 64 hours, 96.00.
    """
    ccnl = "metalmeccanico-federmeccanica"
    sick = SicknessEpisode(
        "a", date(2025, 9, 1), date(2026, 4, 10), has_dependants=True
    )
    held = _run(ccnl, sick, month=4, average="1.50")
    none = _run(ccnl, sick, month=4, average="0")

    assert _paid(held) - _paid(none) == Decimal("79.20")
    assert _base(held) - _base(none) == Decimal("96.00")


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
@pytest.mark.parametrize(
    ("first", "last"),
    [(date(2026, 2, 1), date(2026, 2, 28)), (date(2026, 2, 2), date(2026, 2, 27))],
    ids=["calendar-month", "working-days"],
)
def test_a_short_month_away_is_a_month(ccnl: str, first: date, last: date) -> None:
    """February has 20 working days, 160 hours: the month is of 173 all the same."""
    leave = MaternityLeaveEvent(first, last)
    held = _run(ccnl, leave, month=2, average="1.50")

    assert _paid(held) - _paid(_run(ccnl, leave, month=2, average="0")) == Decimal(
        "259.50"
    )


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
@pytest.mark.parametrize("worked", ["133", "136", "150"])
def test_a_week_is_always_its_hours(ccnl: str, worked: str) -> None:
    """March has 176 working hours, 136 besides the week: 60.00 all the same."""
    events = (
        PieceworkEvent(_LAST, Decimal(worked), Decimal(200)),
        OvertimeEvent(_LAST, Decimal(10)),
    )
    held = _run(ccnl, _SICK_WEEK, *events, average="1.50")
    none = _run(ccnl, _SICK_WEEK, *events, average="0")

    assert _paid(held) - _paid(none) == Decimal("60.00")


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
@pytest.mark.parametrize(
    ("employment", "pay"),
    [
        ({"full_time_week_days": 6}, "50.00"),
        (
            {
                "weekly_hours": WeeklyHours(Decimal(20)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
                "work_pattern": WorkPattern(
                    weekday_hours=tuple(map(Decimal, (8, 0, 8, 4, 0, 0, 0)))
                ),
            },
            "24.00",
        ),
    ],
    ids=["six-days", "pattern"],
)
def test_the_hours_are_those_of_the_days_of_the_worker(
    ccnl: str, employment: dict[str, Any], pay: str
) -> None:
    """Five days of six are 33.33 hours; Monday to Wednesday of a pattern 16."""
    last = _WEEK[2] if "work_pattern" in employment else _WEEK[4]
    leave = MaternityLeaveEvent(_WEEK[0], last)
    held = _run(ccnl, leave, average="1.50", **employment)
    none = _run(ccnl, leave, average="0", **employment)

    assert _paid(held) - _paid(none) == Decimal(pay)


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
def test_an_unknown_average_has_a_notice(ccnl: str) -> None:
    """For the role or a month with piecework, in an absence; it does not block."""
    work = PieceworkEvent(_LAST, Decimal(100), Decimal(150))

    assert _codes(_run(ccnl, _SICK_WEEK)) == [False]
    assert _codes(_run(ccnl, _SICK_WEEK, work, roles=None)) == [False]
    assert not _codes(_run(ccnl, _SICK_WEEK, roles=None))
    assert not _codes(_run(ccnl, work))


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
def test_the_hours_at_the_average_are_not_paid_twice(ccnl: str) -> None:
    """Ferie of the same month are paid; hours dated in the sickness are refused."""
    ferie = PieceworkEvent(
        date(2026, 3, 9), Decimal(8), Decimal(0), "average", Decimal("1.50")
    )
    sick = PieceworkEvent(_WEEK[4], Decimal(40), Decimal(0), "average", Decimal("1.50"))
    alone = _paid(_run(ccnl, _SICK_WEEK, average="1.50"))

    held = _run(ccnl, _SICK_WEEK, ferie, average="1.50")
    assert _paid(held) - alone == Decimal("12.00")
    with pytest.raises(InvalidInputError, match="count twice"):
        _run(ccnl, _SICK_WEEK, sick, average="1.50")


@pytest.mark.parametrize(
    "ccnl", ["metalmeccanico-federmeccanica", "metalmeccanico-confapi"]
)
def test_the_two_averages_agree(ccnl: str) -> None:
    """The quarter before has one average."""
    ferie = PieceworkEvent(
        date(2026, 3, 9), Decimal(8), Decimal(0), "average", Decimal("1.40")
    )
    with pytest.raises(InvalidInputError, match=r"is 1\.50 in .* and 1\.40"):
        _run(ccnl, ferie, average="1.50")


@pytest.mark.census("commercio-confcommercio")
def test_a_contract_without_piecework_refuses_an_average() -> None:
    """Zero is accepted: it states none."""
    commercio = "commercio-confcommercio"
    office: dict[str, Any] = {"category": WorkerCategory.IMPIEGATO, "roles": None}

    _run(commercio, average="0", **office)
    with pytest.raises(InvalidInputError, match="has no piecework"):
        _run(commercio, average="1.50", **office)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (_SICK_WEEK, "56.25"),
        (MaternityLeaveEvent(_WEEK[0], _WEEK[4]), "56.25"),
        (PaternityLeaveEvent(_WEEK), "0"),
        (GenderViolenceLeaveEvent(_WEEK), "0"),
    ],
    ids=["sickness", "maternity", "paternity", "violence"],
)
def test_a_closed_list_keeps_the_average_out_of_the_tfr(
    event: WorkEvent, pay: str
) -> None:
    """Chimica affini PMI art. 63 names no piecework: 37.5 hours paid, none counted."""
    full = WeeklyHours(Decimal("37.5"))
    months = [
        _run(
            "chimica-affini-pmi-unionchimica",
            event,
            average=average,
            roles=frozenset(),
            level_code="D",
            weekly_hours=full,
            full_time_weekly_hours=full,
        )
        for average in ("1.50", "0")
    ]

    assert _paid(months[0]) - _paid(months[1]) == Decimal(pay)
    assert _base(months[0]) == _base(months[1])
