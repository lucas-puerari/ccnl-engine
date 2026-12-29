"""Art. 51, signed 2022 PDF p. 70: return after six months of replacement.

The 2024 renewal ERN table p. 37 sets March 2026 level 3 at EUR 1,853.17
and level 4 at EUR 1,938.95. Half the difference is EUR 42.89/month,
so the replacement veteran earns EUR 1,896.06 before other elements.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.duties.inputs import HigherDuties
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.pay_item.models import BaseSalaryEarning, FixedAllowanceEarning
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource

pytestmark = pytest.mark.census("tessile-smi")


def _result(
    duties: HigherDuties, seniority: SeniorityFact | None = None
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2024, 1, 1), None),
            higher_duties=(duties,),
            seniority=seniority,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _base(duties: HigherDuties) -> Decimal:
    result = _result(duties)
    return sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, BaseSalaryEarning)
            or (
                isinstance(item, FixedAllowanceEarning)
                and item.allowance_code == "REPLACEMENT_RETENTION"
            )
        ),
        Decimal(0),
    )


def test_retained_half_after_six_month_replacement() -> None:
    """January 1 through June 30 completes six months; half survives return."""
    assert _base(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), True)
    ) == Decimal("1896.06")


def test_retention_uses_level_difference_not_seniority() -> None:
    """The art. 51 ERN gap stays EUR 85.78 even after a seniority step."""
    result = _result(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), True),
        SeniorityFact.since(date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, FixedAllowanceEarning)
            and item.allowance_code == "REPLACEMENT_RETENTION"
        ),
        Decimal(0),
    ) == Decimal("42.89")


def test_no_retention_before_six_months() -> None:
    """January 1 through June 29 is short of six months."""
    assert _base(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 29), True)
    ) == Decimal("1853.17")


def test_no_retention_without_absent_worker() -> None:
    """The right requires replacing a protected absent worker."""
    assert _base(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), False)
    ) == Decimal("1853.17")


def test_retention_refuses_invalid_higher_level() -> None:
    """A qualifying replacement must identify an existing higher level."""
    with pytest.raises(InvalidInputError):
        _base(HigherDuties("missing", date(2025, 1, 1), date(2025, 6, 30), True))


def test_retention_refuses_lower_level() -> None:
    """Returning from a lower level cannot create a retained pay supplement."""
    with pytest.raises(InvalidInputError):
        _base(HigherDuties("2", date(2025, 1, 1), date(2025, 6, 30), True))


def test_no_retention_when_replacement_ends_this_month() -> None:
    """The retained amount starts after return, not during the replacement."""
    duties = HigherDuties("4", date(2025, 1, 1), date(2026, 3, 31), True)
    assert _base(duties) == Decimal("1853.17")
    assert sum(
        (
            item.amount
            for item in _result(
                duties,
                SeniorityFact.since(date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS),
            ).pay_items
            if isinstance(item, FixedAllowanceEarning)
            and item.allowance_code == "HIGHER_DUTIES"
        ),
        Decimal(0),
    ) == Decimal("85.78")
