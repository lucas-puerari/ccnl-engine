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


def _settlement(months: int) -> ExtraMonthAccrual:
    start = date(2026, 1, 1)
    return ExtraMonthAccrual(
        kind=ExtraMonthKind.THIRTEENTH,
        window=AccrualWindow(start, start, date(2026, 12, 31)),
        months=months,
    )


@pytest.mark.parametrize("months", [0, 1])
def test_only_positive_accrual_uses_ratei_hours(months: int) -> None:
    """Even a single accrued month uses its own hours; zero leaves them unused."""
    hours = DualHours(Decimal(0), Decimal(0), Decimal(100))
    apprentice = Apprentice(
        9, programme=ApprenticeshipProgramme.FIRST_LEVEL, ratei_hours=hours
    )
    result = ratei_apprentice(apprentice, (_settlement(months),), "test-ccnl")

    if months == 0:
        assert result is None
    else:
        assert result is not None
        assert result.hours == hours


def test_the_missing_hours_error_identifies_the_settlement_and_required_hours() -> None:
    """Identify the programme, the contract and the hours the caller must supply."""
    apprentice = Apprentice(9, programme=ApprenticeshipProgramme.FIRST_LEVEL)
    with pytest.raises(MissingRequiredFactError) as exc:
        ratei_apprentice(apprentice, (_settlement(1),), "test-ccnl")
    assert (
        str(exc.value)
        == "the final settlement of a first_level apprentice of 'test-ccnl' "
        "needs the hours its ratei accrued over"
    )
    assert (
        exc.value.remediation
        == "State Apprentice.ratei_hours: school, company training, work."
    )
    assert exc.value.feature == "apprenticeship"
    assert exc.value.ruleset == "test-ccnl"
