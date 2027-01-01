"""Direct checks of the hours used for apprentice ratei settlements."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.dual.settlement.rules import ratei_apprentice
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)


def _one_month() -> ExtraMonthAccrual:
    start = date(2026, 1, 1)
    return ExtraMonthAccrual(
        kind=ExtraMonthKind.THIRTEENTH,
        window=AccrualWindow(start, start, date(2026, 12, 31)),
        months=1,
    )


def test_one_accrued_month_uses_ratei_hours() -> None:
    """Even a single accrued month requires its own hours."""
    hours = DualHours(Decimal(0), Decimal(0), Decimal(100))
    apprentice = Apprentice(
        9, programme=ApprenticeshipProgramme.FIRST_LEVEL, ratei_hours=hours
    )
    result = ratei_apprentice(apprentice, (_one_month(),), "test-ccnl")
    assert result is not None
    assert result.hours == hours


def test_missing_hours_error_identifies_feature() -> None:
    """Missing hours are reported as an apprenticeship fact."""
    apprentice = Apprentice(9, programme=ApprenticeshipProgramme.FIRST_LEVEL)
    with pytest.raises(MissingRequiredFactError) as exc:
        ratei_apprentice(apprentice, (_one_month(),), "test-ccnl")
    assert exc.value.feature == "apprenticeship"


def test_missing_hours_error_explains_remediation() -> None:
    """The error tells the caller which hours must be supplied."""
    apprentice = Apprentice(9, programme=ApprenticeshipProgramme.FIRST_LEVEL)
    with pytest.raises(MissingRequiredFactError) as exc:
        ratei_apprentice(apprentice, (_one_month(),), "test-ccnl")
    assert (
        exc.value.remediation
        == "State Apprentice.ratei_hours: school, company training, work."
    )
