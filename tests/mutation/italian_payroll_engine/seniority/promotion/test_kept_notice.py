"""The notice of increments kept at the amounts of a higher level left.

A worker at the higher level on 1 January who goes back on the 20th: a plan that
does not know the first day of those duties keeps the amounts of the higher level.

- Commercio art. 205, 3 to 4, two increments: 2 x 21.95 = 43.90 and not 2 x 20.66 =
  41.32;
- Turismo art. 158 c. 6, 2 to 3: 72.30 and not 69.72; "a partire dal successivo
  scatto" every one is of the new level, 3 x 34.86 = 104.58 with no notice.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
)
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentChange,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.mutation.italian_payroll_engine.seniority.promotion.test_pilots import (
    _ENGINE,
)

_NOTICE = "seniority_kept_from_higher_level"
_COMMERCIO, _TURISMO = "commercio-confcommercio", "turismo-federalberghi"


def _year(
    ccnl: str,
    level: str,
    seniority: SeniorityFact,
    changes: tuple[EmploymentChange, ...] = (),
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
) -> CompetenceYearResult:
    """Return the year 2026 of one worker.

    Returns:
        The result, its monthly and extra runs.
    """
    return _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                category=category,
                employment_period=EmploymentPeriod(date(2017, 6, 1)),
                seniority=seniority,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=fresh_tax_year(2026),
            employment_changes=changes,
        )
    )


def _noticed(year: CompetenceYearResult) -> dict[int, str]:
    """Return the notice of each month, never a blocker.

    Returns:
        The message by month; the months without the notice are left out.
    """
    found = {}
    for run in year.period_results:
        for issue in run.issues:
            if issue.code == _NOTICE:
                assert not issue.blocks
                assert issue.fact == "seniority"
                found[run.period_id.month] = issue.message
    return found


def _since(day: date, promotion: SeniorityPromotion | None = None) -> SeniorityFact:
    fact = SeniorityFact.since(day, SenioritySource.EMPLOYER_RECORDS)
    return replace(fact, promotion=promotion)


def _down(level: str) -> tuple[EmploymentChange, ...]:
    return (EmploymentChange(date(2026, 1, 20), level_code=level),)


def test_the_notice_names_both_amounts() -> None:
    """Two increments of level 3 paid at level 4, all the year."""
    noticed = _noticed(_year(_COMMERCIO, "3", _since(date(2019, 9, 1)), _down("4")))

    assert set(noticed) == set(range(1, 13))
    assert "left level 3 on 2026-01-20" in noticed[2]
    assert "43.90 a month full time and not 41.32" in noticed[2]


def test_no_notice_once_the_first_day_of_the_duties_is_stated() -> None:
    """The return takes the promotion of 10 December 2025 away."""
    duties = SeniorityPromotion(date(2025, 12, 10), "4")
    year = _year(_COMMERCIO, "3", _since(date(2019, 9, 1), duties), _down("4"))

    assert _noticed(year) == {}


def test_the_notice_ends_when_the_ccnl_reprices_them() -> None:
    """The third matures on 1 June: every one is of level 3 from it."""
    year = _year(_TURISMO, "2", _since(date(2017, 6, 1)), _down("3"))

    assert set(_noticed(year)) == set(range(1, 6))


def test_a_promotion_has_no_notice() -> None:
    """The amounts kept are the lower ones: 69.72 and not 72.30."""
    year = _year(_TURISMO, "3", _since(date(2019, 9, 1)), _down("2"))

    assert _noticed(year) == {}


def test_no_notice_without_increments() -> None:
    """A worker of September 2025: nothing matured, nothing kept."""
    year = _year(_COMMERCIO, "3", _since(date(2025, 9, 1)), _down("4"))

    assert _noticed(year) == {}


def test_no_notice_with_the_amount_stated() -> None:
    """The amount on the payslip is a fact, whatever the level left."""
    left = SeniorityPromotion(date(2025, 12, 10), "3")
    fact = replace(
        _since(date(2019, 9, 1), left), earned=EarnedIncrements(2, Decimal("43.90"))
    )

    assert _noticed(_year(_COMMERCIO, "4", fact)) == {}


@pytest.mark.parametrize(
    ("ccnl", "levels", "category", "months"),
    [
        ("multiservizi-anip", ("3", "2"), WorkerCategory.IMPIEGATO, 12),
        ("multiservizi-anip", ("3", "2"), WorkerCategory.OPERAIO, 0),
        ("metalmeccanico-federmeccanica", ("B1", "C3"), WorkerCategory.OPERAIO, 0),
    ],
    ids=["kept", "operai-at-once", "at-once"],
)
def test_the_notice_is_for_who_keeps_the_amounts(
    ccnl: str, levels: tuple[str, str], category: WorkerCategory, months: int
) -> None:
    """Multiservizi art. 22 keeps them for the impiegati only."""
    high, low = levels
    year = _year(ccnl, high, _since(date(2021, 9, 1)), _down(low), category=category)

    assert len(_noticed(year)) == months
