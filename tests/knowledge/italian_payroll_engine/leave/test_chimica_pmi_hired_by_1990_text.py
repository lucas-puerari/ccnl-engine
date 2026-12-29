"""Chimica PMI art. 21 C (Chimica - Concia, PDF p. 149): hired by 31 July 1990.

"C. oltre i 18 anni: [...] lavoratori di cui ai gruppi 1), 2) e 3) dell'art.
11 assunti fino al 31.7.1990: 5 settimane + 2 giorni": 27 days on weeks of
five working days.  Hired from 1 August 1990 they have 25, as the operai
(group 4) of any hire date.  Art. 11 (p. 56) puts impiegati and operai in the
levels B, C and D: the category stated for the worker decides.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.cohort.rules import cohort_issue, with_cohorts
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CCNL = load_ccnl("chimica-affini-pmi-unionchimica")
_LAST = date(1990, 7, 31)
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _request(
    level: str, hired: date | None, category: WorkerCategory | None = None
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=None if hired is None else EmploymentPeriod(hired, None),
            seniority=None,
            employer=SimpleNamespace(subsector=None, legacy_section_applicable=None),
            work_province=None,
            level_code=level,
            category=category,
            full_time_week_days=None,
        ),
    )


@pytest.mark.parametrize(
    ("level", "category", "hired", "days"),
    [
        ("E", None, _LAST, 27),
        ("H", None, _LAST, 27),
        ("E", None, date(1990, 8, 1), 25),
        ("C", _OPERAIO, _LAST, 25),
        ("C", _IMPIEGATO, _LAST, 27),
        ("D", _OPERAIO, _LAST, 25),
        ("D", None, _LAST, 25),
    ],
    ids=[
        "impiegato",
        "quadro",
        "hired-in-august",
        "operaio",
        "impiegato-of-C",
        "operaio-of-D",
        "category-not-stated",
    ],
)
def test_the_ferie_of_the_workers_hired_by_july_1990(
    level: str, category: WorkerCategory | None, hired: date, days: int
) -> None:
    """27 days for impiegati and quadri, 25 for a later hire or an operaio."""
    request = _request(level, hired, category)
    work = with_cohorts(_CCNL, request, PeriodId(2026, 3)).work_rules
    assert work is not None
    assert work.leave_rules is not None

    got = work.leave_rules.annual_days(420, date(2026, 3, 1))

    assert got == Decimal(days)


def test_an_unstated_hire_date_blocks_the_ferie() -> None:
    """The ferie mature: without the hire date their days are not known."""
    context = SimpleNamespace(
        request=_request("E", None), contract=SimpleNamespace(ccnl=_CCNL)
    )

    issue = cohort_issue(cast("RunContext", context))

    assert issue is not None
    assert issue.code == "hire_cohort_unknown"
