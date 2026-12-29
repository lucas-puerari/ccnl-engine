"""Operai agricoli e florovivaisti: the days of CISOA and the 10% of the employer.

R is the renewal of 28 May 2026 (PDF pages).

- Art. 64 (R p. 40): on top of the Cassa integrazione "una integrazione alla
  indennità di legge, nella misura del 10 per cento del salario giornaliero
  contrattuale relativo al profilo professionale di appartenenza", due "anche negli
  altri casi di integrazione salariale CISOA previsti da leggi speciali".
- INPS, allegato on the CISOA: "CISOA = (80% * RG) * (1 - 5,84%)", with the ratei
  of the thirteenth and fourteenth; no ceiling for the weather (D.Lgs. 148/2015
  art. 18 c. 2); 90 days a year (L. 457/1972 art. 8).
- INPS msg. 2418/2026: from 1 July to 31 December 2026 INPS pays the weather stops
  itself, to the fixed-term workers too, from half a day and out of the 90 days.

Area 2 hired in January 2020, March 2026: 1,330.25 + 34.08 of increments, a 26th is
52.47; a fixed-term worker has no increments, 51.16.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    PART_TIME,
    agri_run,
    otd_run,
    posted,
    provincial,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal


def _stop(
    month: int,
    *days: int,
    hours: str = "6.5",
    before: int | None = 0,
    other: bool = False,
) -> WeatherStopEvent:
    """Return the days of ``month`` 2026 the work was stopped.

    Returns:
        The event of the month.
    """
    stops = tuple(WeatherStopDay(date(2026, month, d), D(hours)) for d in days)
    return WeatherStopEvent(stops, days_in_year=before, other_cause=other)


def _lines(result: PeriodResult) -> tuple[Decimal, Decimal, Decimal]:
    """Return the pay taken off, the CISOA advanced and the 10%.

    Returns:
        The three amounts, zero for a line that is not there.
    """
    found = posted(result)
    return (
        found.get("evt0_days", D(0)),
        found.get("evt0_inps", D(0)),
        found.get("evt0_top_up", D(0)),
    )


def _codes(result: PeriodResult) -> dict[str, bool]:
    return {i.code: i.blocks for i in result.issues if i.code.startswith("farm_stop")}


def _blockers(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues if i.blocks}


def test_three_days_of_a_permanent_worker() -> None:
    """1,364.33 / 26 x 3 = 157.42; x 14/12 x 80% x 94.16% = 138.35; 10% = 15.74.

    The TFR counts the whole month, 104.95, and the CISOA is out of the INPS base:
    1,416.80 - 157.42 + 15.74 = 1,275.12, whose 8.84% is 112.72 (112.71 on the whole
    euro) and whose 0.50%, off the TFR, is 6.38 for the 7.09 of a month worked.
    The month is worth 7.47 net more than one worked.
    """
    whole, run = agri_run(), agri_run(_stop(3, 10, 11, 12))
    assert _lines(run) == (D("157.42"), D("138.35"), D("15.74"))
    assert (posted(run)["tfr"], posted(whole)["tfr"]) == (D("98.57"), D("97.86"))
    assert posted(run)["inps_employee"] == D("112.71")
    assert run.period_net - whole.period_net == D("7.47")
    assert _codes(run) == {"farm_stop_requirement": False}
    assert _blockers(run) <= _blockers(whole)


def test_the_element_of_the_province_is_in_the_contractual_wage() -> None:
    """(1,330.25 + 200) / 26 x 3 x 10% = 17.66, and 0.39 of the increments."""
    run = agri_run(_stop(3, 10, 11, 12), element=provincial("200"))
    assert _lines(run)[2] == D("18.05")


def test_a_part_timer() -> None:
    """24 hours of 39: a day is of four hours and the amounts are 24/39."""
    run = agri_run(_stop(3, 10, 11, 12, hours="4"), **PART_TIME)
    assert _lines(run) == (D("96.88"), D("85.14"), D("9.69"))


def test_the_days_inps_pays_itself() -> None:
    """July 2026, 1,432.17: half a day each on two days, 10% of 55.08 = 5.51."""
    run = agri_run(_stop(7, 20, 21, hours="4", before=None), month=7)
    assert _lines(run) == (D("55.08"), D(0), D("5.51"))
    assert not _codes(run)
    assert _blockers(run) <= _blockers(agri_run(month=7))


def test_a_fixed_term_worker_in_those_months() -> None:
    """The 10% alone, 1,398.09 / 26 x 2 x 10% = 10.75, and the TFR of the days."""
    run, plain = otd_run("100", _stop(7, 20, 21), month=7), otd_run("100", month=7)
    assert _lines(run) == (D(0), D(0), D("10.75"))
    assert posted(run)["tfr"] - posted(plain)["tfr"] == D("9.28")
    assert _blockers(run) <= _blockers(plain)


def test_another_cause_in_those_months() -> None:
    """Lack of work in July: the employer advances it, 1,432.17 / 26 = 55.08."""
    run = agri_run(_stop(7, 20, other=True), month=7)
    assert _lines(run) == (D("55.08"), D("48.41"), D("5.51"))
    issue = next(i for i in run.issues if i.code == "farm_stop_requirement")
    assert "six months" in issue.message


@pytest.mark.parametrize(
    ("event", "asked"),
    [
        (_stop(3, 10, before=None), False),
        (_stop(4, 20, before=None), True),
        (_stop(4, 20, before=89), False),
    ],
    ids=["march", "past-ninety", "stated"],
)
def test_the_days_of_the_year_not_stated(event: WeatherStopEvent, asked: bool) -> None:
    """They are asked only when 90 could be passed."""
    run = agri_run(event, month=event.event_date.month)
    assert ("farm_stop_days_unknown" in _codes(run)) is asked


def test_a_worker_hired_in_the_year() -> None:
    """Hired on 1 April 2026: no 90 days before the 20th."""
    hired = EmploymentPeriod(date(2026, 4, 1))
    run = agri_run(_stop(4, 20, before=None), month=4, employment_period=hired)
    assert "farm_stop_days_unknown" not in _codes(run)


@pytest.mark.parametrize(
    ("event", "reason"),
    [
        (_stop(3, 8), "Sunday"),
        (_stop(4, 6), "paid holiday"),
        (_stop(3, 10, hours="6"), "a whole day of 6.50 hours"),
        (_stop(7, 20, hours="3"), "half a day of 6.50 hours"),
        (_stop(3, 10, 11, before=89), "90 days a year and 89 are used"),
    ],
    ids=["sunday", "easter-monday", "short", "short-july", "past-ninety"],
)
def test_days_the_law_does_not_pay(event: WeatherStopEvent, reason: str) -> None:
    """L. 457/1972 artt. 8-9 and the INPS sheet of the CISOA."""
    with pytest.raises(InvalidInputError, match=reason):
        agri_run(event, month=event.event_date.month)


def test_a_fixed_term_worker_out_of_those_months() -> None:
    """L. 457/1972 art. 8: the CISOA is of the permanent workers."""
    with pytest.raises(InvalidInputError, match="a fixed-term worker"):
        otd_run("100", _stop(3, 10))
