"""Chimica affini PMI, art. 45 A: what a sickness past the comporto stops.

Text of 2009, PDF p. 208: "Le assenze dal lavoro per malattia e infortunio non sul
lavoro sono computate agli effetti di tutti gli istituti contrattuali entro i limiti
della conservazione del posto sopra previsto."  Renewal of 23 February 2026 (p. 11),
the 90 days of a certified disability: "non decorrerà la retribuzione e l'anzianità in
riferimento ad ogni istituto".

The four weeks of ferie go on by law, not by the words of the contract (D.Lgs. 66/2003
art. 10; art. 7 Directive 2003/88/EC, Court of Justice C-350/06).  A day of ferie is "un
quinto dell'orario medio settimanale" (art. 21, p. 148): they are 20 days on any week.

Ill from Monday 3 November 2025 to 30 November 2026, level D at 2,267.00:

- hired in 2024, 215 working days are 43 weeks, to 30 August: September to November do
  not count.  13th 9 / 12, 1,700.25, where 2,267.00 was paid.
- hired in 2010, 260 days are 52 weeks, to 1 November: November alone.  13th 11 / 12,
  2,078.08.  On a six-day week 260 days end on 1 September: 9 / 12.
- Ferie of 2026: an entitlement of 20 days is whole; one of 25 (impiegato from 2010) is
  (11 x 25 + 20) / 12 = 24.583, on six days (9 x 25 + 3 x 20) / 12 = 23.75; the 23 of
  an operaio of group 4, (11 x 23 + 20) / 12 = 22.75, and his 25 from 19 years of
  service (hired in 2005) 24.583, as the impiegato.
- Part time on Monday to Wednesday, 22.5 hours: the 215 days are those of the week of
  the firm, so they end on the same 30 August.  13th 2,267.00 x 0.6 x 9 / 12 =
  1,020.15; the ferie are 20 fifths of his own week.
- Permits of a semi-continuous shift, 16 hours: 9 / 12, 12.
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
    WorkPattern,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory
    from italian_payroll_engine.year.results import CompetenceYearResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_NEW, _OLD = date(2024, 1, 1), date(2010, 1, 1)
_NONE: frozenset[str] = frozenset()
_THREE_DAYS = WorkPattern(
    weekday_hours=(*(Decimal("7.5"),) * 3, *(Decimal(0),) * 4),
)
_ILL = SicknessEpisode(
    "long",
    date(2025, 11, 3),
    date(2026, 11, 30),
    hospital_stays=(),
    serious_illness=False,
    excluded_comporto_days=(),
    in_wage_guarantee=False,
)


def _year(
    category: WorkerCategory = OPERAIO,
    hired: date = _NEW,
    *,
    roles: frozenset[str] = _NONE,
    week_days: int = 5,
    ended: date | None = None,
    pattern: WorkPattern | None = None,
) -> CompetenceYearResult:
    hours = WeeklyHours(Decimal("37.5"))
    return PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="chimica-affini-pmi-unionchimica",
                level_code="D",
                roles=roles,
                contract_type=Permanent(),
                category=category,
                employment_period=EmploymentPeriod(
                    hired, ended, TerminationCause.DISMISSAL if ended else None
                ),
                weekly_hours=(
                    hours if pattern is None else WeeklyHours(Decimal("22.5"))
                ),
                work_pattern=pattern,
                full_time_weekly_hours=hours,
                full_time_week_days=week_days,
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(60)),
            default_facts=PeriodFacts(),
            periods={
                f"2026-{month:02d}-regular": PeriodFacts(events=(_ILL,))
                for month in range(1, 12)
            },
        )
    )


def _matured(result: CompetenceYearResult, bucket: LeaveBucket) -> Decimal:
    balances = result.period_results[-1].closing_state.accrual.leave.balances
    (found,) = (b.accrued_twelfths for b in balances if b.bucket is bucket)
    return round(found / 12, 3)


def _paid(result: CompetenceYearResult, item: str) -> Decimal:
    (amount,) = (
        i.amount
        for r in result.period_results
        for i in r.pay_items
        if i.item_id == item
    )
    return amount


@pytest.mark.parametrize(
    ("hired", "week_days", "roles", "amount"),
    [
        pytest.param(_NEW, 5, _NONE, "1700.25", id="215-days"),
        pytest.param(
            _NEW, 5, frozenset({"certified_disability"}), "1700.25", id="disabled"
        ),
        pytest.param(_OLD, 5, _NONE, "2078.08", id="260-days"),
        pytest.param(_OLD, 6, _NONE, "1700.25", id="260-days-of-six"),
    ],
)
def test_the_thirteenth(
    hired: date, week_days: int, roles: frozenset[str], amount: str
) -> None:
    """The months within the comporto and December."""
    found = _year(hired=hired, week_days=week_days, roles=roles)

    assert _paid(found, "base_salary_2026-12-thirteenth") == Decimal(amount)


@pytest.mark.parametrize(
    ("category", "hired", "week_days", "days"),
    [
        pytest.param(OPERAIO, _NEW, 5, "20", id="twenty"),
        pytest.param(OPERAIO, _NEW, 6, "20", id="twenty-on-six-days"),
        pytest.param(OPERAIO, _OLD, 5, "22.75", id="twenty-three"),
        pytest.param(OPERAIO, date(2005, 1, 1), 5, "24.583", id="operaio-twenty-five"),
        pytest.param(IMPIEGATO, _OLD, 5, "24.583", id="twenty-five"),
        pytest.param(IMPIEGATO, _OLD, 6, "23.75", id="twenty-five-on-six-days"),
    ],
)
def test_the_ferie(
    category: WorkerCategory, hired: date, week_days: int, days: str
) -> None:
    """No less than four weeks a year, 20 fifths of a week."""
    found = _year(category, hired, week_days=week_days)

    assert _matured(found, LeaveBucket.FERIE) == Decimal(days)


def test_a_vertical_part_time() -> None:
    """The comporto of a full-timer, the 13th and the ferie of his own week."""
    found = _year(pattern=_THREE_DAYS)

    assert _paid(found, "base_salary_2026-12-thirteenth") == Decimal("1020.15")
    assert _matured(found, LeaveBucket.FERIE) == Decimal(20)


def test_the_permits() -> None:
    """The hours of the semi-continuous shifts stop in September."""
    found = _year(roles=frozenset({"turno_semicontinuo"}))

    assert _matured(found, LeaveBucket.ROL) == Decimal(12)
