"""Pulizia artigianato art. 58: the apprentices.

Renewal of 27 October 2022, PDF pages, and of 17 December 2025.

- Point 7 (p. 21): the share of the tabellare of the level of destination, for the
  four groups of point 6 (pp. 19-20).  The third group lasts eighteen months and its
  table has three "years", 65%, 80% and 90%: read as three half-years, as point 5
  names "semestre".  The special allowance is not in the share and is paid whole.
- Point 7 (p. 21): never more than the net pay of a worker of the same level.
- Point 7 bis (2025, p. 5): increments of 6.00 euro every two years from 2026.
- Point 4 (p. 18): an end in the probation pays "le ore effettivamente prestate".

Tabellare and special allowance of March 2026: 2, 1,523.52 and 113.58; 3S,
1,476.67 and 109.86; 4, 1,348.10 and 93.73; 5, 1,304.97 and 88.17.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"
_FIRST = "1-gruppo-4anni-L5"
_SECOND = "2-gruppo-3anni-L3S-L3"
_THIRD = "3-gruppo-18mesi-L4-L5"
_FOURTH = "4-gruppo-impiegati-30mesi-L4-L2"


def _run(level: str, track: str, elapsed: int, **worker: Any) -> PeriodResult:  # noqa: ANN401
    fields: dict[str, Any] = {
        "employment_period": EmploymentPeriod(date(2026, 1, 1))
    } | worker
    fields.setdefault("contract_type", Apprentice(months_elapsed=elapsed, track=track))
    return commercio_run(ccnl_id=_ID, level_code=level, **fields)


@pytest.mark.parametrize(
    ("level", "track", "elapsed", "pay", "whole"),
    [
        ("5", _FIRST, 11, "913.48", "1001.65"),
        ("5", _FIRST, 12, "1043.98", "1132.15"),
        ("5", _FIRST, 24, "1174.47", "1262.64"),
        ("5", _FIRST, 36, "1255.41", "1343.58"),
        ("3S", _SECOND, 0, "1033.67", "1143.53"),
        ("3S", _SECOND, 12, "1181.34", "1291.20"),
        ("3S", _SECOND, 24, "1329.00", "1438.86"),
        ("5", _THIRD, 5, "848.23", "936.40"),
        ("5", _THIRD, 6, "1043.98", "1132.15"),
        ("5", _THIRD, 12, "1174.47", "1262.64"),
        ("4", _THIRD, 12, "1213.29", "1307.02"),
        ("2", _FOURTH, 0, "1066.46", "1180.04"),
        ("2", _FOURTH, 12, "1218.82", "1332.40"),
        ("2", _FOURTH, 24, "1371.17", "1484.75"),
    ],
)
def test_the_share_of_the_tabellare(
    level: str, track: str, elapsed: int, pay: str, whole: str
) -> None:
    """The month after ``elapsed``, and the month with the special allowance.

    The fourth year is whole, 1,393.14, and is cut to the net pay of a worker of
    the level: 1,393.14 x (1 - 9.19%) / (1 - 5.84%) = 1,343.58.
    """
    result = _run(level, track, elapsed)

    assert amounts(result, "base_salary") == [Decimal(pay)]
    assert result.period_gross == Decimal(whole)


@pytest.mark.parametrize(
    ("level", "track"), [("6", _THIRD), ("1", _FOURTH), ("2", _SECOND)]
)
def test_the_levels_a_group_leaves_out(level: str, track: str) -> None:
    """The run stops."""
    with pytest.raises(OutOfScopeError):
        _run(level, track, 0)


@pytest.mark.parametrize(
    ("months", "paid"),
    [(23, []), (24, ["6"]), (48, ["12"])],
    ids=["two-years", "past-them", "four-years"],
)
def test_the_increments_of_the_apprentice(months: int, paid: list[str]) -> None:
    """Six euro for each two years of the service that counts."""
    counted = SeniorityFact(months, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS)
    result = _run("5", _FIRST, 24, seniority=counted)

    assert [a for a in amounts(result, "seniority") if a] == [Decimal(a) for a in paid]


@pytest.mark.parametrize(
    ("hired", "elapsed", "paid"),
    [
        (date(2023, 4, 1), 35, []),
        (date(2023, 3, 1), 36, []),
        (date(2021, 3, 1), 60, ["42.34"]),
    ],
    ids=["in-training", "kept-on", "kept-on-two-years-ago"],
)
def test_the_increments_and_the_training_before_2026(
    hired: date, elapsed: int, paid: list[str]
) -> None:
    """Point 7 bis: "già in forza al 1° gennaio 2026 [...] decorre da pari data".

    Level 3 in March 2026.  The service of who was still in training on 1 January
    counts from that day.  Who was qualified by then, on 29 February 2024, is no
    apprentice of the clause: five years from the hire, two increments of 21.17.
    """
    period = EmploymentPeriod(hired)
    result = _run("3", _SECOND, elapsed, employment_period=period)

    assert [a for a in amounts(result, "seniority") if a] == [Decimal(a) for a in paid]


@pytest.mark.parametrize(
    ("hired", "elapsed", "unemployed", "pay"),
    [
        (date(2023, 4, 1), 35, False, "1283.48"),
        (date(2023, 3, 1), 36, False, "1371.73"),
        (date(2022, 3, 1), 48, False, "1426.09"),
        (date(2023, 3, 1), 36, True, "1426.09"),
    ],
    ids=["last-month", "kept-on", "after-a-year", "from-unemployment"],
)
def test_the_pay_of_the_worker_kept_on(
    hired: date, elapsed: int, *, unemployed: bool, pay: str
) -> None:
    """Point 7: "la stessa regola si applica al lavoratore ex apprendista".

    Level 3, 1,426.09 and 101.81: 90% to the thirty-sixth month, then the whole
    pay.  In the year of the lower contributions it is cut to the net pay of the
    level: 1,527.90 x (1 - 9.19%) / (1 - 5.84%) = 1,473.54, less 101.81.
    """
    contract = Apprentice(
        months_elapsed=elapsed, track=_SECOND, hired_on_unemployment_benefit=unemployed
    )
    result = _run(
        "3",
        _SECOND,
        elapsed,
        contract_type=contract,
        employment_period=EmploymentPeriod(hired),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]


def test_a_dismissal_in_the_probation_pays_the_days() -> None:
    """Level 2 in its second month: 7 days of 22, 70% of 1,523.52, not ten."""
    result = _run(
        "2",
        _FOURTH,
        1,
        category=WorkerCategory.IMPIEGATO,
        full_time_week_days=5,
        employment_period=EmploymentPeriod(
            date(2026, 2, 2),
            date(2026, 3, 10),
            TerminationCause.DISMISSAL,
            just_cause=False,
            probation_until=date(2026, 3, 31),
        ),
    )

    assert amounts(result, "base_salary") == [Decimal("339.33")]
