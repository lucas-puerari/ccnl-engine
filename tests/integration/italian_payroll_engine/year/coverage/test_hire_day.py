"""The year plans read the tables of the first month on the hire day too.

Università ARAN, Tecnologi: the table starts on 25 February 2026.  A
Tecnologo hired on 24 February has no table on any day of his February;
hired on the 25th or later he is paid his days under it, in a single run
(550.00 less 550.00 x .80 x .025 = 539.00 for the 25th) and in both plans.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    Employment,
    PayrollEngine,
    PeriodResult,
    TaxYearPlan,
)
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.period.builders import EMPLOYER
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import PaymentsResult

_CCNL = "universita-tecnologi-aran"
_ENGINE = PayrollEngine.bundled()


def _employment(hired: date) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code="TECNOLOGO",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        seniority=new_hire(2026),
        pension_fund=NoPensionFund(),
        roles=frozenset(),
    )


def _run_id(result: PeriodResult) -> str:
    assert result.run is not None
    return result.run.run_id


def _years(hired: date) -> tuple[PaymentsResult, PaymentsResult]:
    plan = CompetenceYearPlan(
        year=2026, employment=_employment(hired), employer=EMPLOYER
    )
    return (
        _ENGINE.calculate_competence_year(plan),
        _ENGINE.calculate_tax_year(TaxYearPlan(2026, (plan,))),
    )


def test_a_hire_before_the_table_keeps_february_uncovered() -> None:
    """Hired on the 24th: February has no table and both plans set it aside."""
    for year in _years(date(2026, 2, 24)):
        uncovered = [str(r.payment.run_id) for r in year.uncovered_runs]
        assert uncovered == ["2026-02-regular"]
        assert _run_id(year.period_results[0]) == "2026-03-regular"


@pytest.mark.parametrize(("day", "gross"), [(25, "539.00"), (26, None)])
def test_a_hire_under_the_table_pays_february_on_every_path(
    day: int, gross: str | None
) -> None:
    """The single run and both plans pay the same days of February."""
    hired = date(2026, 2, day)
    single = regular_period(
        ccnl_id=_CCNL, level_code="TECNOLOGO", month=2, employment=_employment(hired)
    )
    for year in _years(hired):
        assert year.uncovered_runs == ()
        february = year.period_results[0]
        assert _run_id(february) == "2026-02-regular"
        assert february.period_gross == single.period_gross
    if gross is not None:
        assert str(single.period_gross) == gross
