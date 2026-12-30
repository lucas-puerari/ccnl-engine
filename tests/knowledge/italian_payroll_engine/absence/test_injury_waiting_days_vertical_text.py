"""The waiting days of a work injury, in a part time of some days of the week.

D.P.R. 1124/1965 art. 73: "il sessanta per cento della retribuzione stessa [...]
per i giorni successivi fino a quando sussiste la carenza dell'assicurazione",
and the duty "compete, altresì, per le giornate Festive".  FIPE art. 191, Turismo
art. 170, Federturismo art. 124, Commercio art. 193 and Studi art. 123 pay the
same 60% for the three days; Autoscuole and Edilizia ANCE impiegati pay them
whole after the probation, in which the law alone is due.

Monday to Wednesday, 24 hours of 40.  READING: a day without work due is not
taken off, and the monthly pay holds it at more than the 60%.  Hurt on Monday 8
June 2026 two days of work are lost, on Tuesday one, on Wednesday none: FIPE
level 3, 1,101.36 / 26 = 42.36 a day, 84.72 off and 50.83 back.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_FIPE = "pubblici-esercizi-fipe-angem"
_COMMERCIO = "commercio-confcommercio"
_FEDERTURISMO = "industria-turistica-federturismo"
_DAY, _NONE = Decimal(8), Decimal(0)
_THREE_DAYS = WorkPattern((_DAY,) * 3 + (_NONE,) * 4)
_FIVE_DAYS = WorkPattern((_DAY,) * 5 + (_NONE,) * 2)
_HIRED = date(2020, 1, 1)
_PROBATION = EmploymentPeriod(date(2026, 5, 4), probation_until=date(2026, 6, 30))


@dataclass(frozen=True)
class _Work:
    """An employment of three days of eight hours, unless ``pattern`` differs."""

    ccnl: str
    level: str
    contract: Permanent | Apprentice = field(default_factory=Permanent)
    period: EmploymentPeriod = field(default_factory=lambda: EmploymentPeriod(_HIRED))
    subsector: str | None = None
    category: WorkerCategory = WorkerCategory.OPERAIO
    pattern: WorkPattern = _THREE_DAYS


#: The work, then what is taken off and paid back by the day of the injury.
_CASES = {
    "pubblici-esercizi-fipe-angem": (
        _Work(_FIPE, "3"),
        "84.72 50.83",
        "42.36 25.42",
        "0 0",
    ),
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": (
        _Work("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "3"),
        "82.71 49.63",
        "41.35 24.81",
        "0 0",
    ),
    "turismo-federalberghi": (
        _Work("turismo-federalberghi", "4"),
        "81.31 48.79",
        "40.66 24.40",
        "0 0",
    ),
    "turismo-federalberghi-alberghi-minori": (
        _Work("turismo-federalberghi-alberghi-minori", "4"),
        "81.00 48.60",
        "40.51 24.31",
        "0 0",
    ),
    "industria-turistica-federturismo": (
        _Work(_FEDERTURISMO, "C1"),
        "86.68 52.01",
        "43.34 26.00",
        "0 0",
    ),
    "industria-turistica-federturismo-travel": (
        _Work(_FEDERTURISMO, "C1", subsector="imprese_viaggi_turismo"),
        "84.23 50.54",
        "42.12 25.27",
        "0 0",
    ),
    "commercio-confcommercio": (
        _Work(_COMMERCIO, "5"),
        "78.39 47.03",
        "39.20 23.52",
        "0 0",
    ),
    "commercio-confcommercio-apprentice": (
        _Work(_COMMERCIO, "5", Apprentice(6)),
        "66.23 39.74",
        "33.11 19.87",
        "0 0",
    ),
    "terziario-confesercenti": (
        _Work("terziario-confesercenti", "V"),
        "78.39 47.03",
        "39.20 23.52",
        "0 0",
    ),
    "dmo-federdistribuzione": (
        _Work("dmo-federdistribuzione", "V"),
        "78.39 47.03",
        "39.20 23.52",
        "0 0",
    ),
    "studi-professionali-confprofessioni": (
        _Work("studi-professionali-confprofessioni", "3S"),
        "81.51 48.91",
        "40.76 24.46",
        "0 0",
    ),
    "autoscuole-unasca-probation": (
        _Work("autoscuole-unasca", "1", period=_PROBATION),
        "69.48 41.69",
        "34.73 20.84",
        "0 0",
    ),
    "edilizia-ance-impiegati-probation": (
        _Work(
            "edilizia-ance-impiegati",
            "7",
            period=_PROBATION,
            category=WorkerCategory.IMPIEGATO,
        ),
        "156.52 93.91",
        "78.26 46.96",
        "0 0",
    ),
    "multiservizi-cooperative-confapi-probation": (
        _Work(
            "multiservizi-cooperative-confapi",
            "4",
            period=_PROBATION,
            category=WorkerCategory.IMPIEGATO,
        ),
        "95.44 57.26",
        "47.72 28.63",
        "0 0",
    ),
}
_DAYS = {"monday": 8, "tuesday": 9, "wednesday": 10}


def _injured(
    work: _Work, first: date, last: date, month: int | None = None
) -> dict[str, Decimal]:
    """Run the month of the injury, or the ``month`` stated.

    Returns:
        The amount of each item of the injury by its kind.
    """
    hours = sum(work.pattern.weekday_hours or (), Decimal(0))
    result = run(
        "regular",
        month or first.month,
        hired=_HIRED,
        ccnl=work.ccnl,
        period=work.period,
        events=(WorkInjuryEvent(first, last),),
        employment={
            "level_code": work.level,
            "contract_type": work.contract,
            "category": work.category,
            "weekly_hours": WeeklyHours(hours),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            "full_time_week_days": 5,
            "work_pattern": work.pattern,
        },
        employer={"subsector": work.subsector},
    )
    return {
        i.item_id.rsplit("_evt0_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.parametrize(
    ("work", "day", "expected"),
    [
        pytest.param(
            work, day, amounts, id=f"{name}-{day}", marks=pytest.mark.census(work.ccnl)
        )
        for name, (work, *expected) in _CASES.items()
        for day, amounts in zip(_DAYS, expected, strict=True)
    ],
)
def test_the_waiting_days_of_an_injury(work: _Work, day: str, expected: str) -> None:
    """The days of work alone are taken off, and paid back at the 60%."""
    first = date(2026, 6, _DAYS[day])
    items = _injured(work, first, date(2026, 6, _DAYS[day] + 3))
    off, back = (Decimal(x) for x in expected.split())
    assert (items.get("abs", _NONE), items.get("crnz", _NONE)) == (off, back)
    assert items.keys() <= {"abs", "crnz"}


def test_the_indemnified_days_keep_their_deduction() -> None:
    """Hurt on Wednesday 10, away to the 17th: from Sunday 14 INAIL pays.

    From Monday to Wednesday no day of work is left in the week, six of the
    quota, 254.16, and INAIL and FIPE bring them to it.
    """
    items = _injured(_CASES[_FIPE][0], date(2026, 6, 10), date(2026, 6, 17))
    assert items == {
        "abs": Decimal("254.16"),
        "inail": Decimal("119.53"),
        "intg": Decimal("134.63"),
    }


def test_a_whole_month_away_after_an_injury_on_its_eve() -> None:
    """Hurt on Tuesday 30 June, away to 31 July: 24 of the 26 days of July.

    Wednesday 1 July is paid 60%, Thursday and Friday stay in the pay: 1,101.36
    less 2 x 42.36 is 1,016.64, and 16.94 are lost.
    """
    items = _injured(_CASES[_FIPE][0], date(2026, 6, 30), date(2026, 7, 31), 7)
    assert items == {
        "abs": Decimal("1016.64"),
        "crnz": Decimal("25.42"),
        "inail": Decimal("836.69"),
        "intg": Decimal("137.59"),
    }


def test_a_holiday_on_a_day_off_keeps_its_own_rule() -> None:
    """Hurt on 23 December: Thursday 24 is off, the 25th and the 26th holidays.

    Two days of 42.36 off, 60% back and the rest as holidays: nothing lost.
    """
    items = _injured(_CASES[_FIPE][0], date(2026, 12, 23), date(2026, 12, 26))
    assert items == {
        "abs": Decimal("84.72"),
        "crnz": Decimal("50.83"),
        "intg": Decimal("33.89"),
    }


@pytest.mark.parametrize(
    ("work", "expected"),
    [
        pytest.param(
            _Work(_FIPE, "3", pattern=_FIVE_DAYS), ("211.80", "127.08"), id="five-days"
        ),
        pytest.param(
            _Work(_FEDERTURISMO, "C1", subsector="stabilimenti_balneari"),
            ("130.02", "130.02"),
            id="paid-whole",
        ),
    ],
)
def test_what_does_not_move(work: _Work, expected: tuple[str, str]) -> None:
    """The full-time week keeps its sixth day; days paid whole keep both lines."""
    items = _injured(work, date(2026, 6, 10), date(2026, 6, 13))
    assert (items["abs"], items["crnz"]) == tuple(Decimal(x) for x in expected)
