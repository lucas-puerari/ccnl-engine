"""Operai agricoli e florovivaisti: the 26 days of ferie of art. 36.

Renewal of 28 May 2026, PDF p. 22: "un periodo di ferie retribuito pari a 26
giornate lavorative"; who is hired or leaves in the year has "tanti dodicesimi delle
ferie per quanti sono i mesi di servizio", the "frazione di mese superiore ai 15
giorni" being a month.  A day is a 26th of the month (art. 50, p. 29).  A fixed-term
worker has them in the terzo elemento (art. 50: 8.33%).  "Per i giovani di età
inferiore o superiore ai 16 anni, si applica l'art. 23 della legge 17.10.1967, n. 977":
"non può essere inferiore a giorni 30" under sixteen, 20 over (Normattiva, in force
from 23 October 1999): days, not working days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    FLOWERS,
    agri_run,
    otd_run,
    posted,
    provincial,
)

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_MARCH = EmploymentPeriod(
    date(2026, 3, 2), date(2026, 3, 31), TerminationCause.RESIGNATION
)


@pytest.mark.parametrize(
    ("day", "days"),
    [(16, "26"), (17, "0")],
    ids=["sixteen-days-of-march", "fifteen-days-of-march"],
)
def test_the_first_month_of_the_leave(day: int, days: str) -> None:
    """Hired on the 16th, a twelfth of 26 days in March; on the 17th, none."""
    result = agri_run(employment_period=EmploymentPeriod(date(2026, 3, day)))

    assert [b.accrued * 12 for b in result.leave_balances] == [D(days)]


@pytest.mark.parametrize(
    ("worker", "due"),
    [
        ({}, "110.85"),
        ({"element": provincial("200")}, "127.52"),
        ({"sector": FLOWERS}, "113.93"),
    ],
    ids=["agricoli", "provincial-wage", "florovivaisti"],
)
def test_the_leave_left_at_the_end(worker: dict[str, Any], due: str) -> None:
    """One twelfth not taken, 26 / 12 = 2.1667 days of a 26th.

    1,330.25 / 12 = 110.85; with 200.00 of excess 1,530.25 / 12 = 127.52; a
    florovivaista 1,367.21 / 12 = 113.93.
    """
    result = posted(agri_run(employment_period=_MARCH, **worker))

    assert result["leave_ferie"] == D(due)


def test_the_leave_of_who_is_under_sixteen() -> None:
    """The first year of a qualifica: 26 days of a week of six are 30.33 of calendar."""
    contract = Apprentice(
        months_elapsed=0,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        track="qualifica",
        school_year=2,
        hours=DualHours(school=D(69), company_training=D(20), work=D(80)),
    )
    hired = EmploymentPeriod(date(2026, 3, 1))
    result = agri_run(contract_type=contract, employment_period=hired)

    (days,) = [b.accrued * 12 for b in result.leave_balances]
    assert days == D(26)
    assert days / 6 * 7 >= D(30)


def test_no_leave_apart_for_a_fixed_term_worker() -> None:
    """The 8.33% is in the 239.60 of terzo elemento on 100 hours."""
    result = otd_run("100", employment_period=_MARCH)

    assert result.leave_balances == ()
    assert posted(result)["terzo_elemento"] == D("239.60")
    assert "leave_ferie" not in posted(result)
