"""Type specifications for the request's contract and employer inputs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.employer.inputs import EmployerProfile
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.validators import FieldSpec

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def contract_field_specs(request: PeriodCalculationRequest) -> tuple[FieldSpec, ...]:
    """Return type checks for the contract, employer and history fields.

    Returns:
        The contract-related field specifications of the request.
    """
    return (
        (
            "contract_type",
            request.contract_type,
            (Permanent, Apprentice, FixedTerm),
            False,
        ),
        ("employer", request.employer, EmployerProfile, False),
        (
            "contribution_history",
            request.contribution_history,
            ContributionHistory,
            True,
        ),
        ("events", request.events, (tuple, list), False),
        (
            "public_end_of_service",
            request.public_end_of_service,
            PublicEndOfService,
            True,
        ),
    )
