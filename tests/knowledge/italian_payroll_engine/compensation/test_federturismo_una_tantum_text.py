"""Industria turistica: the una tantum of the renewal of 21 December 2024.

Renewal, p. 38 (scan, OCR checked on the page image): "un importo “una tantum”
di euro 450 lorde [...] gennaio 2025: 225 euro, giugno 2025: 225 euro"; "Per i
soli dipendenti del comparto Imprese di Viaggio e turismo e congressi" 320
euro: "Febbraio 2025: 100 euro, Giugno 2025: 110 euro, Novembre 2025: 110 euro";
"riproporzionati in base ai mesi di servizio prestati nel periodo luglio -
dicembre 2024, considerando mese intero quello con più di 15 giorni"; "Per i
lavoratori part time [...] in proporzione all'entità della prestazione"; "anche
in caso di cessazione del rapporto di lavoro prima dell'erogazione".

- Hired on 16 October 2024: sixteen days of October, three sixths, 112.50 each
  time; on 17 October: two sixths, 75.00.  Twenty hours: 112.50.
- Left on 31 January 2025: 225 + 225 = 450.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    PriorYearTaxFacts,
    TerminationCause,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_ALWAYS = EmploymentPeriod(date(2020, 1, 1))
_HOTEL, _TRAVEL = "strutture_alberghiere", "imprese_viaggi_turismo"


def _paid(
    month: int,
    subsector: str | None = _HOTEL,
    *,
    period: EmploymentPeriod = _ALWAYS,
    level: str = "C2",
    hours: str = "40",
    contract: Permanent | Apprentice | None = None,
) -> Decimal:
    request = SimpleNamespace(
        period_id=PeriodId(year=2025, month=month),
        payment_date=date(2025, month, 27),
        level_code=level,
        employment_period=period,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        contract_type=contract or Permanent(),
        category=None,
        prior_year=PriorYearTaxFacts(),
        una_tantum_reduced_months=Decimal(0),
        employer=SimpleNamespace(subsector=subsector),
        una_tantum_advance=None,
    )
    events, _ = una_tantum_events(
        cast("PeriodCalculationRequest", request),
        load_ccnl("industria-turistica-federturismo"),
        RunKind.REGULAR,
    )
    return sum((event.amount for event in events), Decimal(0))


@pytest.mark.parametrize(
    ("subsector", "months"),
    [
        (None, {1: "225", 6: "225"}),
        (_HOTEL, {1: "225", 6: "225"}),
        ("pubblici_esercizi", {1: "225", 6: "225"}),
        (_TRAVEL, {2: "100", 6: "110", 11: "110"}),
        ("agenzie_viaggio_minori", {2: "100", 6: "110", 11: "110"}),
    ],
)
def test_each_comparto_pays_its_tranches(
    subsector: str | None, months: dict[int, str]
) -> None:
    """450 euro in two sums; 320 in three in the travel firms."""
    paid = {m: _paid(m, subsector) for m in range(1, 13)}
    assert {m: a for m, a in paid.items() if a} == {
        m: Decimal(a) for m, a in months.items()
    }


@pytest.mark.parametrize("level", ["A1", "D2"])
def test_the_sum_is_the_same_at_every_level(level: str) -> None:
    """The text gives one figure and an apprentice has it whole."""
    assert _paid(1, level=level) == Decimal(225)


def test_an_apprentice_has_the_whole_sum() -> None:
    """No reduction is printed."""
    apprentice = Apprentice(months_elapsed=12, hired_on_unemployment_benefit=False)
    assert _paid(1, contract=apprentice) == Decimal(225)


@pytest.mark.parametrize(
    ("hired", "expected"),
    [
        (date(2024, 10, 16), "112.50"),
        (date(2024, 10, 17), "75.00"),
        (date(2024, 12, 22), "0"),
    ],
)
def test_the_sum_follows_the_months_of_the_second_half_of_2024(
    hired: date, expected: str
) -> None:
    """A month counts with more than fifteen days."""
    assert _paid(6, period=EmploymentPeriod(hired)) == Decimal(expected)


def test_a_part_timer_has_the_share_of_the_hours() -> None:
    """Twenty hours of forty."""
    assert _paid(1, hours="20") == Decimal("112.50")


@pytest.mark.parametrize(
    ("ended", "month", "expected"),
    [(date(2025, 1, 31), 1, "450"), (date(2025, 3, 10), 3, "225")],
)
def test_the_rest_falls_due_with_the_last_pay(
    ended: date, month: int, expected: str
) -> None:
    """The tranches still to come are paid when the employment ends."""
    period = EmploymentPeriod(
        date(2020, 1, 1), ended, TerminationCause.RESIGNATION, just_cause=False
    )
    assert _paid(month, period=period) == Decimal(expected)
