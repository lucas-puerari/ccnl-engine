"""Chimica PMI art. 21 C (Chimica - Concia, PDF p. 149): hired by 31 July 1990.

"C. oltre i 18 anni: [...] lavoratori di cui ai gruppi 1), 2) e 3) dell'art.
11 assunti fino al 31.7.1990: 5 settimane + 2 giorni": 27 days on weeks of
five working days.  Hired from 1 August 1990 they have 25, as the operai
(group 4) of any hire date.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.agreement.cohort.rules import cohort_issue, with_cohorts
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.period.inputs import EmploymentPeriod
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CCNL = load_ccnl("chimica-affini-pmi-unionchimica")
_LAST = date(1990, 7, 31)


def _request(level: str, hired: date | None) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=None if hired is None else EmploymentPeriod(hired, None),
            seniority=None,
            employer=SimpleNamespace(subsector=None, legacy_section_applicable=None),
            work_province=None,
            level_code=level,
            category=None,
        ),
    )


@pytest.mark.parametrize(
    ("level", "hired", "days"),
    [
        ("E", _LAST, 27),
        ("H", _LAST, 27),
        ("E", date(1990, 8, 1), 25),
        ("C", _LAST, 25),
    ],
    ids=[
        "impiegato",
        "quadro",
        "hired-in-august",
        "operaio",
    ],
)
def test_the_ferie_of_the_workers_hired_by_july_1990(
    level: str, hired: date, days: int
) -> None:
    """27 days for impiegati and quadri, 25 for a later hire or an operaio."""
    request = _request(level, hired)
    work = with_cohorts(_CCNL, request, PeriodId(2026, 3)).work_rules
    assert work is not None
    assert work.leave_rules is not None

    got = work.leave_rules.annual_days(420, date(2026, 3, 1))

    assert got == Decimal(days)


def test_an_unstated_hire_date_changes_no_amount() -> None:
    """No accrual of ferie in this CCNL: the open cohort raises no issue."""
    context = SimpleNamespace(
        request=_request("E", None), contract=SimpleNamespace(ccnl=_CCNL)
    )

    assert cohort_issue(cast("RunContext", context)) is None
