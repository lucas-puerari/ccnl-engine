"""Informatica PMI (Unimatica): the ferie and permits of a sickness past the comporto.

CCNL of 12 April 2006, art. 58 (p. 101), art. 68 of the printed edition of 2021 (p.
112), operai: "Si computano come servizio, agli effetti della maturazione del diritto
alle ferie, i periodi di assenza: per malattia ed infortunio nei limiti della
conservazione del posto".  The article of the impiegati (art. 77) has no such limit.
Renewal of 8 April 2025 (p. 7), the 90 days a certified disability adds: "non
decorrerà la retribuzione e l'anzianità in riferimento ad ogni [istituto]".

The four weeks of the law mature in any sickness (D.Lgs. 66/2003 art. 10; art. 7
Directive 2003/88/EC, Court of Justice C-350/06): 20 of the 22.5 days of a year, 24
of 27 on six days.  Permits: 16 and 32 hours a year.

Ill from 1 July 2025, the comporto ends on 28 September 2026 (365 days and the 90 of
an absence over a month).  A year of it is 2.5 days of 7.8 hours, 19.5 hours.

The end of the employment on 31 December 2026, level 5 at 2,065.18, a day over
21.67 is 95.316: nine months at 22.5 and three at 20 are 21.875 days, 2,085.04, where
the impiegato has 22.5, 2,144.61.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory
    from italian_payroll_engine.year.results import CompetenceYearResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_HIRED = date(2025, 1, 1)
_ILL = SicknessEpisode(
    "long",
    date(2025, 7, 1),
    date(2026, 11, 30),
    hospital_stays=(),
    serious_illness=False,
    excluded_comporto_days=(),
)
_DISABLED = frozenset({"certified_disability"})
_NONE: frozenset[str] = frozenset()


def _year(
    category: WorkerCategory | None,
    roles: frozenset[str] = _NONE,
    *,
    week_days: int = 5,
    ended: date | None = None,
) -> CompetenceYearResult:
    hours = WeeklyHours(Decimal(39))
    return PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="informatica-pmi-unimatica",
                level_code="5",
                roles=roles,
                contract_type=Permanent(),
                category=category,
                employment_period=EmploymentPeriod(
                    _HIRED, ended, TerminationCause.DISMISSAL if ended else None
                ),
                weekly_hours=hours,
                full_time_weekly_hours=hours,
                full_time_week_days=week_days,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            default_facts=PeriodFacts(),
            periods={
                f"2026-{month:02d}-regular": PeriodFacts(events=(_ILL,))
                for month in range(1, 12)
            },
        )
    )


def _matured(result: CompetenceYearResult) -> dict[LeaveBucket, Decimal]:
    """Return the days of ferie and the hours of permits of the year.

    Returns:
        By bucket, to the thousandth.
    """
    balances = result.period_results[-1].closing_state.accrual.leave.balances
    return {b.bucket: round(b.accrued_twelfths / 12, 3) for b in balances}


@pytest.mark.parametrize(
    ("category", "roles", "week_days", "ferie", "months"),
    [
        pytest.param(IMPIEGATO, _NONE, 5, "22.5", 12, id="impiegato"),
        pytest.param(OPERAIO, _NONE, 5, "21.875", 12, id="operaio"),
        pytest.param(OPERAIO, _NONE, 6, "26.25", 12, id="operaio-six-days"),
        pytest.param(IMPIEGATO, _DISABLED, 5, "21.875", 9, id="disabled"),
        pytest.param(OPERAIO, _DISABLED, 5, "21.875", 9, id="disabled-operaio"),
    ],
)
def test_what_a_year_matures(
    category: WorkerCategory,
    roles: frozenset[str],
    week_days: int,
    ferie: str,
    months: int,
) -> None:
    """September to November mature the four weeks alone, and no permit if disabled."""
    found = _matured(_year(category, roles, week_days=week_days))

    assert found[LeaveBucket.FERIE] == Decimal(ferie)
    assert found[LeaveBucket.ROL] == round(Decimal(16 * months) / 12, 3)
    assert found[LeaveBucket.EX_FESTIVITA] == round(Decimal(32 * months) / 12, 3)


@pytest.mark.parametrize(
    ("category", "amount"),
    [
        pytest.param(IMPIEGATO, "2144.61", id="impiegato"),
        pytest.param(OPERAIO, "2085.04", id="operaio"),
    ],
)
def test_the_ferie_left_at_the_end(category: WorkerCategory, amount: str) -> None:
    """59.57 less for the three months of an operaio past the comporto."""
    year = _year(category, ended=date(2026, 12, 31))
    paid = [
        item.amount
        for result in year.period_results
        for item in result.pay_items
        if item.item_id.startswith("leave_ferie")
    ]

    assert paid == [Decimal(amount)]
