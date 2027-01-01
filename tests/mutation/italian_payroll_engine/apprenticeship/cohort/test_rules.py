"""Structured errors for dated dual apprenticeship cohorts."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.cohort.rules import dual_cohort
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipPeriod,
)
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level


def _choose(apprentice: Apprentice, hired: date | None) -> Apprentice:
    """Apply a dated old track to the matching level.

    Returns:
        The apprentice selected for the cohort.
    """
    track = ApprenticeshipPercentage(
        name="old",
        destination_levels=("5",),
        periods=(
            ApprenticeshipPeriod(
                months_from=0, months_until=None, percentage=Decimal("0.45")
            ),
        ),
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        signed_before=date(2026, 12, 4),
    )
    contract = SimpleNamespace(
        apprenticeship=(track,), meta=SimpleNamespace(ccnl_id="example")
    )
    level = cast("Level", SimpleNamespace(code="5"))
    return dual_cohort(cast("CCNL", contract), level, apprentice, hired)


def test_missing_date_error_identifies_ruleset_and_remedy() -> None:
    """A dated cohort without a start identifies the missing employment fact."""
    with pytest.raises(MissingRequiredFactError) as raised:
        _choose(Apprentice(0, programme=ApprenticeshipProgramme.FIRST_LEVEL), None)
    error = raised.value
    assert str(error) == "the dual apprentice cohort needs the contract start date"
    assert error.feature == "apprenticeship"
    assert error.ruleset == "example"
    assert error.remediation == "State Employment.employment_period."


def test_wrong_cohort_error_identifies_track_field() -> None:
    """An incompatible named track identifies the input field and feature."""
    apprentice = Apprentice(
        0, programme=ApprenticeshipProgramme.FIRST_LEVEL, track="new"
    )
    with pytest.raises(InvalidInputError) as raised:
        _choose(apprentice, date(2026, 12, 3))
    error = raised.value
    assert str(error) == "the named apprentice track belongs to another cohort"
    assert error.field == "Apprentice.track"
    assert error.feature == "apprenticeship"
