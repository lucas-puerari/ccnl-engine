"""Direct checks for the overlap between hourly parental leave and nursing rest."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.cumulation import (
    validators,
)
from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    NursingRestEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


@pytest.mark.parametrize(
    ("agreement", "from_day", "rest_days", "rejected"),
    [
        (False, 3, (2, 3), 2),
        (False, 3, (3,), None),
        (False, 4, (2, 3), 2),
        (False, 4, (4,), None),
        (None, 4, (2,), None),
        (True, 4, (2,), None),
        (False, None, (2,), None),
    ],
)
def test_only_overlap_under_the_general_criterion_is_rejected(
    agreement: bool | None,
    from_day: int | None,
    rest_days: tuple[int, ...],
    rejected: int | None,
) -> None:
    """The effective date lifts the restriction only for its own and later days."""
    clause = (
        None
        if from_day is None
        else ParentalHourlyClause(
            day_hours=Decimal(6),
            effective_from=date(2026, 3, from_day),
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        )
    )
    born = date(2025, 6, 1)
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, day), Decimal(4)) for day in (2, 3)),
        born,
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=date(2025, 9, 1),
        local_hourly_agreement=agreement,
    )
    allowed = replace(leave, local_hourly_agreement=True)
    rests = NursingRestEvent(
        tuple(LeaveHours(date(2026, 3, day), Decimal(2)) for day in rest_days), born
    )
    unrelated = DisabilityPermitEvent((), (LeaveHours(date(2026, 3, 2), Decimal(2)),))
    events = (allowed, unrelated, rests, leave)
    if rejected is None:
        validators.check_cumulation(iter(events), clause)
    else:
        with pytest.raises(InvalidInputError) as caught:
            validators.check_cumulation(iter(events), clause)
        assert (caught.value.code, caught.value.field, caught.value.feature) == (
            "invalid_input",
            "HourlyParentalLeaveEvent.hours",
            "parental_leave",
        )
        assert str(caught.value).startswith(
            "HourlyParentalLeaveEvent.hours: the leave by the hour cannot fall "
            f"on a day of nursing rest ({date(2026, 3, rejected)})"
        )
