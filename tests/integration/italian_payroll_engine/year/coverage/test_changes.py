"""Annual coverage follows the level actually used by each run."""

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine import PayrollEngine, TaxYearPlan
from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.compensation.models import Level
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.seniority.inputs import SeniorityPromotion
from tests.knowledge.italian_payroll_engine.period.builders import competence_year


class _LevelGap(BundledKnowledgeRepository):
    def __init__(self, missing: str) -> None:
        self.missing = missing

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        levels = tuple(
            _without_august(level) if level.code == self.missing else level
            for level in ccnl.levels
        )
        return ccnl.model_copy(update={"levels": levels})


def _without_august(level: Level) -> Level:
    start, end = date(2026, 8, 1), date(2026, 9, 1)
    periods = []
    for period in level.base_salary.periods:
        if period.valid_from < start:
            periods.append(period.model_copy(update={"valid_until": start}))
        if period.valid_until is None or period.valid_until > end:
            periods.append(period.model_copy(update={"valid_from": end}))
    return level.model_copy(
        update={
            "base_salary": level.base_salary.model_copy(
                update={"periods": tuple(periods)}
            )
        }
    )


@pytest.mark.parametrize("api", ["competence", "tax"])
@pytest.mark.parametrize(
    ("missing", "promotion_day", "august_uncovered"),
    [
        ("D1", 15, True),
        ("D2", 15, True),
        ("D2", 1, False),
    ],
)
def test_promotion_changes_coverage(
    api: str,
    missing: str,
    promotion_day: int,
    august_uncovered: bool,
) -> None:
    """A mid-month promotion reads both levels; a first-day one reads only the new."""
    plan = replace(
        competence_year(),
        employment_changes=(
            EmploymentChange(date(2026, 8, promotion_day), level_code="D1"),
        ),
    )
    engine = PayrollEngine(repository=_LevelGap(missing))
    result = (
        engine.calculate_competence_year(plan)
        if api == "competence"
        else engine.calculate_tax_year(TaxYearPlan(2026, (plan,)))
    )
    uncovered = {u.payment.run_id.month for u in result.uncovered_runs}
    assert (8 in uncovered) is august_uncovered
    assert any(p.period_id.month == 9 for p in result.period_results)


@pytest.mark.parametrize("api", ["competence", "tax"])
def test_a_gap_in_the_middle_stretch_of_three_sets_the_month_aside(api: str) -> None:
    """D2 to D1 on 10 August, back to D2 on 20 August, D1 missing in August."""
    plan = replace(
        competence_year(),
        employment_changes=(
            EmploymentChange(date(2026, 8, 10), level_code="D1"),
            EmploymentChange(date(2026, 8, 20), level_code="D2"),
        ),
    )
    engine = PayrollEngine(repository=_LevelGap("D1"))
    result = (
        engine.calculate_competence_year(plan)
        if api == "competence"
        else engine.calculate_tax_year(TaxYearPlan(2026, (plan,)))
    )
    assert {u.payment.run_id.month for u in result.uncovered_runs} == {8}
    assert any(p.period_id.month == 9 for p in result.period_results)


def test_a_promotion_stated_in_the_seniority_reads_both_levels() -> None:
    """D2 to D1 on 15 August, stated as the worker's promotion, D2 missing."""
    plan = competence_year()
    seniority = plan.employment.seniority
    assert seniority is not None
    promoted = replace(
        plan.employment,
        seniority=replace(
            seniority, promotion=SeniorityPromotion(date(2026, 8, 15), "D2")
        ),
        level_code="D1",
    )
    result = PayrollEngine(repository=_LevelGap("D2")).calculate_competence_year(
        replace(plan, employment=promoted)
    )
    assert 8 in {u.payment.run_id.month for u in result.uncovered_runs}
