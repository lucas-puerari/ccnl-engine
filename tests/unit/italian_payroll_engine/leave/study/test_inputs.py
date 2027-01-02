"""Validation of study permit inputs."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
from italian_payroll_engine.leave.study.models import StudyPermitKind


@pytest.mark.parametrize(
    ("kind", "hours_before", "days_before", "field", "message"),
    [
        (
            StudyPermitKind.EXAM_SELECTION,
            Decimal(1),
            None,
            "hours_taken_before",
            "State prior exam permits in days, not hours",
        ),
        (
            StudyPermitKind.EXAM_PREPARATION,
            Decimal(0),
            1,
            "days_taken_before",
            "Prior permit days apply only to exam and selection days",
        ),
        (StudyPermitKind.EXAM_SELECTION, Decimal(0), -1, "days_taken_before", None),
    ],
)
def test_incompatible_prior_permits_are_rejected(
    kind: StudyPermitKind,
    hours_before: Decimal,
    days_before: int | None,
    field: str,
    message: str | None,
) -> None:
    """Prior days and hours must match the type of permit."""
    with pytest.raises(InvalidInputError) as raised:
        StudyPermitEvent(date(2026, 1, 1), kind, Decimal(1), hours_before, days_before)
    assert raised.value.field == f"StudyPermitEvent.{field}"
    assert raised.value.feature == "leave"
    if message is not None:
        assert str(raised.value) == message
