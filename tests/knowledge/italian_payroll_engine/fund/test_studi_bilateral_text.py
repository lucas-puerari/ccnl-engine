"""Studi professionali: the bilateral bodies, the dues, the fine, the travels.

Testo ufficiale of April 2026, PDF pages.

- Art. 13 (pp. 30-31): 29 euro a month for twelve months, 2 of them of the
  worker, whole for a part time; an employer outside pays 43 euro for fourteen
  months, in every institute and in the TFR, "non è riproporzionabile".
- Art. 16 c. 3 (p. 35): 24 euro once for each worker enrolled at CADIPROF.
- Art. 10 (p. 28): the dues of the delegation of the worker.
- Art. 157 (p. 133): a fine "non eccedente l'importo di 4 ore di retribuzione";
  art. 155: a late start is withheld and fined of as much.
- Art. 116 (p. 114): a transfer pays the diaria "per sé e per ciascun
  convivente a carico"; "per i figli [...] è ridotta a tre quinti".
- Art. 24 D (pp. 53-55): the passages of level of the health area.

Level 3, 1,750.37 a month: four hours are 41.19.

Art. 115 c. 4 (pp. 113-114): a mission of more than 8 and up to 24 hours has a
daily allowance of 15 euro, a longer one 30 euro a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import DisciplinaryFineEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


def _run(*events: WorkEvent, level: str = "3", **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        *events,
        ccnl_id="studi-professionali-confprofessioni",
        level_code=level,
        **worker,
    )


def _member(*, inside: bool = True) -> EmployerProfile:
    funds = frozenset({"cadiprof", "ebipro"}) if inside else frozenset()
    return EmployerProfile(headcount=Headcount(5), contractual_funds=funds)


def _posted(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("hired", "employer"),
    [(date(2026, 3, 2), "51.00"), (date(2026, 2, 2), "27.00")],
    ids=["month-of-the-hiring", "month-after"],
)
def test_the_enrolment_at_cadiprof(hired: date, employer: str) -> None:
    """20 and 7 euro a month, and 24 once; 2 euro of the worker."""
    result = _run(employer=_member(), employment_period=EmploymentPeriod(hired))

    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal(employer)
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal(2)


def test_the_element_of_an_employer_outside_is_in_the_tfr() -> None:
    """43 euro more in the pay and in the base of the TFR."""
    inside, outside = (_run(employer=_member(inside=i)) for i in (True, False))

    def base(result: PeriodResult) -> Any:  # noqa: ANN401
        (decision,) = (d for d in result.decisions if d.capability == "tfr")
        return decision.inputs["base"]

    assert outside.period_gross - inside.period_gross == Decimal(43)
    assert base(outside) - base(inside) == Decimal(43)


def test_the_dues_of_the_delegation() -> None:
    """15 euro off the net pay, the amount the delegation names."""
    result = _run(union_dues_amount=Decimal(15), union_dues_from=date(2026, 3, 1))

    assert amounts(result, "union_dues") == [Decimal(15)]


@pytest.mark.parametrize(
    ("fine", "withheld"),
    [("10.30", "10.30"), ("41.19", "41.19"), ("100", "41.19")],
    ids=["late-hour", "four-hours", "above"],
)
def test_the_fine_stops_at_four_hours(fine: str, withheld: str) -> None:
    """Off the net pay: the gross does not move."""
    result = _run(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine)))

    assert result.period_gross == Decimal("1750.37")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]


@pytest.mark.parametrize(
    ("dependants", "children", "paid"),
    [(0, 0, "60.00"), (1, 0, "120.00"), (1, 2, "192.00")],
    ids=["alone", "with-the-spouse", "with-two-children"],
)
def test_the_diaria_of_a_transfer(dependants: int, children: int, paid: str) -> None:
    """Two days at 30, once for each dependant and three fifths a child."""
    move = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=2,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
        mission_hours=Decimal(48),
        relocation=True,
        dependants=dependants,
        dependent_children=children,
    )

    assert amounts(_run(move), "2026-03-regular_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("level", "hired", "reached"),
    [
        ("4", date(2026, 1, 1), False),
        ("4", date(2025, 11, 1), True),
        ("4S", date(2025, 6, 1), False),
        ("4S", date(2024, 6, 1), True),
        ("3", date(2020, 1, 1), False),
    ],
)
def test_the_passages_of_the_health_area(
    level: str, hired: date, *, reached: bool
) -> None:
    """A notice: the job and the experience are for the employer to check."""
    result = _run(level=level, employment_period=EmploymentPeriod(hired))
    codes = {i.code for i in result.issues}

    assert ("level_passage_reached" in codes) is reached


@pytest.mark.parametrize(
    ("days", "hours", "paid"),
    [(1, 9, "15.00"), (1, 24, "15.00"), (2, 25, "60.00")],
    ids=["nine-hours", "a-whole-day", "past-a-day"],
)
def test_the_diaria_of_a_mission(days: int, hours: int, paid: str) -> None:
    """The total length of the mission picks the rate of each day."""
    mission = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
        mission_hours=Decimal(hours),
    )

    assert amounts(_run(mission), "2026-03-regular_evt0") == [Decimal(paid)]
