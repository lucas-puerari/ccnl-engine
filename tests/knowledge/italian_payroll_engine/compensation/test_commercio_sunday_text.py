"""Commercio Confcommercio arts. 156, 157 and 160, Sundays in the 2026 text.

- art. 157 (PDF pp. 184-185): a holiday of the list on a Sunday adds the
  daily quota of the retribuzione di fatto (the monthly pay over 26) to
  the month; 4 November, moved to the first Sunday of November, takes the
  same treatment.  4 October and the patron saint day are in the list;
- in 2026 4 October, 1 November and 8 November are Sundays.  Level IV with
  two scatti earns 1,823.00 in October (1,823.00 / 26 = 70.12) and 1,858.00
  in November, after the last tranche (1,858.00 / 26 = 71.46): one quota in
  October, two in November (1 and 4 November, 142.92), a third where the
  patron is 8 November (214.38).  A patron on 4 October (Bologna) is a
  second holiday of the list on that Sunday: 140.23;
- art. 156 (PDF p. 184): ordinary work on a Sunday at 30%, all-inclusive;
- art. 160 (PDF p. 186): 10% at a motorway fuel station.  Four hours at
  1,823.00 / 168 = 10.8512: 4 x 0.10 x 10.8512 = 4.34, in place of 13.02.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_WORK = load_ccnl("commercio-confcommercio").work_rules
_DAY = date(2026, 6, 1)


@pytest.mark.census("commercio-confcommercio")
def test_the_holidays_on_a_sunday_of_art_157() -> None:
    """The list of the article, 4 November, and the divisor of 26."""
    assert _WORK is not None
    clause = _WORK.sunday_holidays

    assert clause is not None
    assert set(clause.holidays) == {
        "01-01",
        "01-06",
        "easter_monday",
        "04-25",
        "05-01",
        "06-02",
        "08-15",
        "10-04",
        "11-01",
        "11-04",
        "12-08",
        "12-25",
        "12-26",
        "patron",
    }
    assert clause.divisor == Decimal(26)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("month", "patron", "quota"),
    [
        (10, None, "70.12"),
        (10, "10-04", "140.23"),
        (11, None, "142.92"),
        (11, "11-08", "214.38"),
    ],
    ids=["4-october", "patron-4-october", "november", "patron-8-november"],
)
def test_the_sunday_quotas_of_autumn_2026(
    month: int, patron: str | None, quota: str
) -> None:
    """A twenty-sixth of the month for each listed holiday on a Sunday."""
    employer = EmployerProfile(headcount=Headcount(20), patron_saint_day=patron)
    result = commercio_run(month=month, employer=employer)

    assert amounts(result, "sunday_holiday") == [Decimal(quota)]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("code", "rate"), [("TDS_DOMENICA", "0.30"), ("TDS_DOMENICA_AUTOSTRADE", "0.10")]
)
def test_the_sunday_work_of_arts_156_and_160(code: str, rate: str) -> None:
    """30% on a Sunday, 10% at a motorway fuel station."""
    assert _WORK is not None
    assert _WORK.time_supplements is not None
    bands = _WORK.time_supplements.supplement_bands
    band = next(b for b in bands if b.code == code)

    assert band.rate.value_at(_DAY) == Decimal(rate)


@pytest.mark.census("commercio-confcommercio")
def test_an_ordinary_sunday_at_a_motorway_station() -> None:
    """10% for the sub-sector of the employer, 30% elsewhere, with no role."""
    paid = {
        subsector: amounts(
            commercio_run(
                HolidayWorkEvent(
                    date(2026, 3, 8), hours=Decimal(4), kind=HolidayWorkKind.SUNDAY
                ),
                employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            ),
            "2026-03-regular_evt0",
        )
        for subsector in (None, "distribuzione_carburanti_autostradale")
    }

    assert paid == {
        None: [Decimal("13.02")],
        "distribuzione_carburanti_autostradale": [Decimal("4.34")],
    }
