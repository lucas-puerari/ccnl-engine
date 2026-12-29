"""Direct boundary and full-issue oracles for death service."""

from datetime import date

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.termination.death.rules import (
    death_service_shortfall,
    survivor_unknown,
)


@pytest.mark.parametrize(
    ("death", "short"),
    [
        (date(2025, 12, 31), True),
        (date(2026, 1, 1), False),
        (date(2026, 1, 2), False),
    ],
)
def test_anniversary_is_the_first_day_without_a_shortfall(
    death: date, short: bool
) -> None:
    """Two years from 1 January 2024 end at the start of 2026."""
    assert (
        death_service_shortfall(
            2, date(2024, 1, 1), death, permanent=True, probation_until=None
        )
        is short
    )


@pytest.mark.parametrize(
    ("minimum", "permanent", "probation", "short"),
    [
        (None, True, None, False),
        (2, False, None, False),
        (2, True, date(2025, 12, 31), False),
        (2, True, date(2025, 12, 30), True),
    ],
)
def test_only_permanent_workers_past_probation_have_deemed_service(
    minimum: int | None, permanent: bool, probation: date | None, short: bool
) -> None:
    """Death on the last probation day is still within probation."""
    assert (
        death_service_shortfall(
            minimum,
            date(2024, 1, 1),
            date(2025, 12, 31),
            permanent=permanent,
            probation_until=probation,
        )
        is short
    )


def test_leap_day_anniversary_is_the_last_day_of_february() -> None:
    """29 February 2024 plus one year ends on 28 February 2025."""
    assert death_service_shortfall(
        1,
        date(2024, 2, 29),
        date(2025, 2, 27),
        permanent=True,
        probation_until=None,
    )
    assert not death_service_shortfall(
        1,
        date(2024, 2, 29),
        date(2025, 2, 28),
        permanent=True,
        probation_until=None,
    )


def test_unknown_survivor_returns_the_entire_provisional_issue() -> None:
    """Unknown eligibility never blocks the ordinary payment."""
    assert survivor_unknown("termination_notice") == CalculationIssue(
        code="death_survivor_eligibility_unknown",
        message=(
            "Ordinary death indemnities paid: state "
            "TerminationTFREvent.eligible_death_survivor for the surviving "
            "spouse or a minor child already cohabiting and dependent"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability="termination_notice",
        cause=IssueCause.CONDITION,
        blocks=False,
    )
