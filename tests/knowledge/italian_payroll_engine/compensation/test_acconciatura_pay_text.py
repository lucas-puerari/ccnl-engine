"""Acconciatura: the cashier, the cap of the apprentice, the hours not worked.

CCNL of 3 October 2011, PDF pages, and renewal of 20 May 2024.

- Art. 37 (p. 42): "Oltre alla normale retribuzione, al 'cassiere' verrà corrisposta
  una indennità mensile di cassa nella misura del 10% del minimo retributivo
  tabellare nazionale".  Art. 40 (p. 44): the thirteenth is "una mensilità di
  retribuzione globale".
- Art. 25 point 7 (2024, p. 5): the pay of an apprentice "non potrà superare - per
  effetto delle minori trattenute contributive - la retribuzione netta del
  lavoratore non apprendista di analogo livello", the one kept on too.
- Art. 14 (p. 22): an hour is the monthly pay over 173; a day is 8 hours.

Minimi: level 2, 1,552.68 from January 2026 and 1,573.78 from October; level 3,
1,472.00 in March.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"


def _run(*events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    fields: dict[str, Any] = {
        "level_code": "3",
        "category": WorkerCategory.OPERAIO,
    } | worker
    return commercio_run(*events, ccnl_id=_ID, **fields)


@pytest.mark.parametrize(
    ("month", "run", "roles", "gross"),
    [
        (3, None, {"cassiere"}, "1732.73"),
        (10, None, {"cassiere"}, "1755.94"),
        (12, PayrollRun.thirteenth(2026, 12), {"cassiere"}, "1755.94"),
        (3, None, set(), "1577.46"),
    ],
    ids=["march", "october", "thirteenth", "not-a-cashier"],
)
def test_the_cashier(
    month: int, run: PayrollRun | None, roles: set[str], gross: str
) -> None:
    """10% of the minimo of level 2: 155.27, and 157.38 from October.

    Beside the minimo and three increments of 8.26, 24.78.
    """
    result = _run(
        month=month,
        run=run,
        level_code="2",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset(roles),
    )

    assert result.period_gross == Decimal(gross)


def test_the_apprentice_is_capped_at_the_net_of_the_level() -> None:
    """The tenth half-year is at 100%: 1,472.00 x (1 - 9.19%) / (1 - 5.84%)."""
    result = _run(
        contract_type=Apprentice(months_elapsed=54, track="gruppo_1"),
        employment_period=EmploymentPeriod(date(2021, 9, 1)),
        seniority=SeniorityFact(0, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS),
    )

    assert amounts(result, "base_salary") == [Decimal("1419.63")]


@pytest.mark.parametrize(
    ("hired", "elapsed", "pay"),
    [(date(2021, 3, 1), 60, "1419.63"), (date(2020, 3, 1), 72, "1472.00")],
    ids=["in-the-year-after", "past-it"],
)
def test_the_worker_kept_on(hired: date, elapsed: int, pay: str) -> None:
    """The same cap while the apprentice contributions last, twelve months."""
    result = _run(
        contract_type=Apprentice(
            months_elapsed=elapsed,
            track="gruppo_1",
            hired_on_unemployment_benefit=False,
            suspension_days=(),
        ),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact(0, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]


@pytest.mark.parametrize(("elapsed", "pay"), [(35, "1319.78"), (36, "1497.44")])
def test_the_clerk_kept_on_after_three_years(elapsed: int, pay: str) -> None:
    """Level 2: 85% of 1,552.68 in the training, then the whole, at the cap.

    Art. 25 point 6 (2024, p. 4): "qualifiche impiegatizie è di 3 anni".  1,552.68 x
    (1 - 9.19%) / (1 - 5.84%) = 1,497.44.
    """
    result = _run(
        level_code="2",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(
            months_elapsed=elapsed,
            track="gruppo_3",
            hired_on_unemployment_benefit=False,
            suspension_days=(),
        ),
        employment_period=EmploymentPeriod(date(2023, 4 if elapsed == 35 else 3, 1)),
        seniority=SeniorityFact(0, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]


@pytest.mark.parametrize(
    ("week_days", "hours", "pay"),
    [(5, "8", "69.14"), (5, "40", "345.72"), (6, "4", "34.57")],
    ids=["a-day", "a-week", "four-hours-on-six-days"],
)
def test_the_hours_not_worked(week_days: int, hours: str, pay: str) -> None:
    """1,495.25 / 173 an hour, 8.643064."""
    first = date(2026, 3, 9)
    away = AbsenceEvent(
        first,
        Decimal(hours),
        end_date=date(2026, 3, 13) if hours == "40" else None,
        suspends_accrual=False,
        no_pay_due=False,
    )
    result = _run(away, full_time_week_days=week_days)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(pay)]


def test_a_day_of_the_week_on_six_days() -> None:
    """1,495.25 / 26, the 1/26 art. 28 point 4 (p. 37) prints for a holiday."""
    away = AbsenceEvent(
        date(2026, 3, 9),
        Decimal(7),
        working_days=1,
        suspends_accrual=False,
        no_pay_due=False,
    )
    result = _run(away, full_time_week_days=6)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("57.51")]
