"""Aziende termali art. 30 III: the patron saint's day in an absence.

"Nei casi di assenza dal lavoro, dovuta a malattia od infortunio, gravidanza o
puerperio, nel giorno festivo del S. Patrono l'Azienda integrerà il trattamento
corrisposto dagli istituti assistenziali fino a raggiungere la retribuzione
normale che l'operaio avrebbe percepito".  Level 5 with four increments,
1,811.63 / 26 = 69.68 a day, the saint on 24 March 2026:

- waiting day of the third event of the year, at 66%: 34% more, 23.68;
- past the sixth month from 8 September 2025 INPS pays 66.66% of the day in the
  180 days of the new year, 46.45, and the employer the other 23.23 (18.21 on
  the net pay, where the 46.45 are worth 46.45 / 0.9024 = 51.47 gross);
- maternity: INPS pays 80% of the day with the ratei of the 13th and 14th,
  46.96, and the employer the other 22.72;
- within six months the sickness is whole on the net pay ("retribuzione netta",
  art. 44): 69.68 less the INPS 34.84 is 34.84, where the top-up on the net
  gives 31.08: 3.76 more, the clause saying "retribuzione normale";
- injury of 2 March, INAIL at 60% with x 14 / 12 for the 13th and 14th:
  34.84 x 14 / 12 is about 40.65 a day. The extra over the net top-up is
  about 40.65 / 0.9024 - 40.65 = 4.40;
- injury of November to 27 March, INAIL at 75%: the day alone has
  69.68 - 43.55 x 14 / 12 = 18.87 of the employer. The 27 days of INAIL
  cover the net of the other days even without the clause, leaving 18.87 more;
- injury of 23 March: the 24th is a waiting day, paid in full: nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import MaternityLeaveEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_CODE = "absence_holiday_category_unknown"
_HIRED = date(2018, 1, 1)

type _Absence = tuple[SicknessEpisode | MaternityLeaveEvent | WorkInjuryEvent, ...]


def _sick(name: str, first: date, last: date) -> SicknessEpisode:
    return SicknessEpisode(name, first, last, short_absence_exempt=False)


_THIRD: _Absence = (
    _sick("a", date(2026, 3, 2), date(2026, 3, 3)),
    _sick("b", date(2026, 3, 9), date(2026, 3, 10)),
    _sick("c", date(2026, 3, 23), date(2026, 3, 27)),
)
_LONG: _Absence = (_sick("long", date(2025, 9, 8), date(2026, 3, 27)),)
_WHOLE: _Absence = (_sick("whole", date(2026, 3, 16), date(2026, 3, 27)),)
_LEAVE: _Absence = (MaternityLeaveEvent(date(2026, 2, 2), date(2026, 7, 2)),)

_INJURY: _Absence = (WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31)),)
_INJURY_OLD: _Absence = (WorkInjuryEvent(date(2025, 11, 2), date(2026, 3, 27)),)
_INJURY_WAITING: _Absence = (WorkInjuryEvent(date(2026, 3, 23), date(2026, 3, 31)),)


def _run(
    events: _Absence, category: WorkerCategory | None, patron: str | None = "03-24"
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                full_time_week_days=5,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), patron_saint_day=patron),
            facts=PeriodFacts(events=events),
        )
    )


@pytest.mark.parametrize(
    ("events", "added"),
    [
        (_THIRD, "23.68"),
        (_LONG, "23.23"),
        (_LEAVE, "22.72"),
        (_WHOLE, "3.76"),
        (_INJURY, "4.40"),
        (_INJURY_OLD, "18.87"),
        (_INJURY_WAITING, "0.00"),
    ],
    ids=[
        "waiting-day",
        "month-7",
        "maternity",
        "already-whole",
        "injury",
        "injury-in-its-fifth-month",
        "injury-waiting-day",
    ],
)
def test_the_day_of_an_operaio_reaches_the_normal_pay(
    events: _Absence, added: str
) -> None:
    """The gross with the day stated, less the gross without."""
    day = _run(events, _O).period_gross - _run(events, _O, None).period_gross

    assert day == Decimal(added)


@pytest.mark.parametrize(
    "events",
    [_THIRD, _LONG, _LEAVE, _WHOLE, _INJURY],
    ids=["waiting-day", "month-7", "maternity", "already-whole", "injury"],
)
def test_an_impiegato_has_no_top_up(events: _Absence) -> None:
    """The clause names the operaio."""
    stated, silent = _run(events, _I), _run(events, _I, None)

    assert stated.period_gross == silent.period_gross
    assert _CODE not in {i.code for i in stated.issues}


@pytest.mark.parametrize(
    ("events", "capability"),
    [
        (_THIRD, "sickness"),
        (_LONG, "sickness"),
        (_LEAVE, "maternity_leave"),
        (_INJURY, "workplace_injury"),
    ],
    ids=["waiting-day", "month-7", "maternity", "injury"],
)
def test_the_category_is_asked_when_the_day_depends_on_it(
    events: _Absence, capability: str
) -> None:
    """Not paid and named, with its date."""
    result = _run(events, None)
    (issue,) = (i for i in result.issues if i.code == _CODE)

    assert result.period_gross == _run(events, None, None).period_gross
    assert (issue.capability, issue.fact) == (capability, "category")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "2026-03-24" in issue.message


@pytest.mark.parametrize(
    ("events", "patron"),
    [
        (_WHOLE, "03-24"),
        (_THIRD, None),
        (_THIRD, "03-12"),
        (_LEAVE, None),
        (_LEAVE, "09-19"),
        ((), "03-24"),
        (_INJURY, "09-19"),
        (_INJURY, "03-01"),
        (_INJURY_WAITING, "03-24"),
    ],
)
def test_the_category_is_not_asked_when_the_day_is_the_same(
    events: _Absence, patron: str | None
) -> None:
    """A day already whole, out of the absence or not stated."""
    assert _CODE not in {i.code for i in _run(events, None, patron).issues}


def test_a_national_holiday_has_no_top_up() -> None:
    """Art. 30 I leaves the festività of b) and c) to the law: 6 April 2026."""
    clause = MaternityLeaveEvent(date(2026, 2, 2), date(2026, 7, 2))
    (found,) = (
        d
        for d in _run((clause,), _O, None).decisions
        if d.capability == "maternity_leave" and "integration" in d.inputs
    )

    assert found.inputs["integration"] == 0
