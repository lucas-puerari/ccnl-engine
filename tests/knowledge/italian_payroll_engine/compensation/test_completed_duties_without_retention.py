"""Completed higher duties do not imply a contractual retention rule."""

from datetime import date

from italian_payroll_engine.compensation.duties.rules import _retention_candidate
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.duties.inputs import HigherDuties
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId


def test_completed_replacement_without_retention_has_no_candidate() -> None:
    """A completed replacement needs a retention clause to qualify."""
    ccnl = bundled_repository().load_ccnl("tessile-smi")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.higher_duties is not None
    work = ccnl.work_rules.model_copy(update={"replacement_retention": None})
    without_retention = ccnl.model_copy(update={"work_rules": work})
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="tessile-smi",
        level_code="3",
        higher_duties=(HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), True),),
    )
    assert _retention_candidate(request, without_retention, date(2026, 3, 31)) is None
