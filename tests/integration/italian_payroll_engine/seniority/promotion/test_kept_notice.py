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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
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
from tests.integration.italian_payroll_engine.seniority.promotion.test_pilots import (
    _ENGINE,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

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


def _notices(year: CompetenceYearResult) -> dict[int, CalculationIssue]:
    """Return the notice of each month, never a blocker.

    Returns:
        The issue by month; the months without the notice are left out.
    """
    found = {}
    for run in year.period_results:
        for issue in run.issues:
            if issue.code == _NOTICE:
                assert issue.blocks is False
                assert issue.fact == "seniority"
                found[run.period_id.month] = issue
    return found


def _noticed(year: CompetenceYearResult) -> dict[int, str]:
    """Return the message of the notice of each month.

    Returns:
        The message by month; the months without the notice are left out.
    """
    return {month: issue.message for month, issue in _notices(year).items()}


def _since(day: date, promotion: SeniorityPromotion | None = None) -> SeniorityFact:
    fact = SeniorityFact.since(day, SenioritySource.EMPLOYER_RECORDS)
    return replace(fact, promotion=promotion)


def _down(level: str) -> tuple[EmploymentChange, ...]:
    return (EmploymentChange(date(2026, 1, 20), level_code=level),)


def test_the_notice_names_both_amounts() -> None:
    """Two increments of level 3 paid at level 4, all the year.

    The notice is about seniority and cites the CCNL rule of the increments.
    """
    year = _year(_COMMERCIO, "3", _since(date(2019, 9, 1)), _down("4"))
    noticed = _noticed(year)
    assert set(noticed) == set(range(1, 13))
    assert "left level 3 on 2026-01-20" in noticed[2]
    assert "43.90 a month full time and not 41.32" in noticed[2]
    rules = load_ccnl(_COMMERCIO).parameters.seniority_increments
    issue = _notices(year)[2]
    assert issue.capability == "seniority"
    assert rules.provenance is not None
    assert issue.source == rules.provenance.location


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


_ANAV = "noleggio-autobus-conducente-anav"


def test_the_months_of_a_mid_month_day_count_in_the_month_of_the_day() -> None:
    """Service from 5 Feb 2020, moved from A1 to A2 on 20 Jan 2026.

    Noleggio art. 47: more than 15 days of the month left after the biennium
    start the increment in its month, so the one of 5 Feb 2026 counts in
    February (72 months complete on 12 Feb, 71 on 1 Feb).  The two matured
    before the move keep the amount of A1, 33.10; the third matured after it
    is of A2, 32.19: 2 x 33.10 + 32.19 = 98.39, against 3 x 32.19 = 96.57.
    Without the mid-month count February shows 2 x 33.10 = 66.20 against
    2 x 32.19 = 64.38.
    """
    noticed = _noticed(_year(_ANAV, "A1", _since(date(2020, 2, 5)), _down("A2")))

    assert "98.39 a month full time and not 96.57" in noticed[2]
