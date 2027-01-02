"""AIOP-ARIS effective dates under Arts. 4, 52, 59, 80 and 22."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.role.rules import with_role_transitions
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("sanita-privata-aiop-aris")
_SIGNING = date(2020, 10, 8)
_START = date(2020, 10, 9)
_NOVEMBER = date(2020, 11, 1)
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_ordinary_effects_begin_the_day_after_signing() -> None:
    """The five premiums are 20%, 30%, 30%, 50%, 15%; dues are 1%."""
    rules = _CCNL.work_rules
    assert rules is not None
    terms, dues = rules.time_supplements, rules.union_dues
    assert terms is not None
    assert dues is not None
    assert dues.rate is not None
    assert all(b.rate.period_at(_SIGNING) is None for b in terms.overtime_bands)
    assert dues.rate.period_at(_SIGNING) is None
    assert {b.code: b.rate.value_at(_START) for b in terms.overtime_bands} == {
        "OT_DIURNO": Decimal("0.20"),
        "OT_NOTTURNO": Decimal("0.30"),
        "OT_FESTIVO": Decimal("0.30"),
        "OT_NOTTURNO_FESTIVO": Decimal("0.50"),
        "OT_SUPPLEMENTARE": Decimal("0.15"),
        "OT_ELASTIC_INCREASE": Decimal("0.15"),
        "OT_ELASTIC_PLACEMENT": Decimal("0.15"),
    }
    assert dues.rate.value_at(_START) == Decimal("0.01")


@pytest.mark.parametrize(
    ("grade", "profile", "months", "old", "new"),
    [
        ("B3", "legacy_teacher", 60, "1697.76", "1733.54"),
        ("B3", "legacy_teacher_with_diploma", 180, "1697.76", "1803.61"),
        ("B4", "legacy_educator_or_teacher_with_diploma", 180, "1733.54", "1803.61"),
    ],
    ids=["teacher-to-b4", "teacher-to-c", "educator-to-c"],
)
def test_qualifying_service_already_earned_waits_until_november(
    grade: str, profile: str, months: int, old: str, new: str
) -> None:
    """The last day of October uses the old table row; November uses the new."""
    worker = PeriodCalculationRequest(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code=grade,
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2020, month=10),
        payment_date=_SIGNING,
        roles=frozenset({f"career_{profile}"}),
        seniority=SeniorityFact(
            months,
            date(2020, 9, 30),
            SenioritySource.EMPLOYER_RECORDS,
            career_months=months,
        ),
    )
    october = date(2020, 10, 31)
    before = with_role_transitions(_CCNL, worker, october).level_by_code(grade)
    assert before.transition_to is None
    assert before.base_salary.value_at(october) == Decimal(old)
    after = with_role_transitions(_CCNL, worker, _NOVEMBER).level_by_code(grade)
    assert after.transition_by == _NOVEMBER
    assert after.transition_to is not None
    destination = _CCNL.level_by_code(after.transition_to)
    assert destination.base_salary.value_at(_NOVEMBER) == Decimal(new)
