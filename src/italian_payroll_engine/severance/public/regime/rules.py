"""Resolve the end-of-service regime of contractual public staff."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.metadata.models import CCNLMeta
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FIELD = "Employment.public_end_of_service"
_CUTOFF = date(2001, 1, 1)
_SOURCE = "DPCM 20 December 1999 art. 1, as amended by DPCM 2 March 2001"


def _notice(code: str, message: str) -> CalculationIssue:
    """Describe a decision made without an explicit regime or administrator.

    Returns:
        A non-blocking notice attached to the result.
    """
    return CalculationIssue(
        code=code,
        capability="inps_employee",
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _check_tfs(regime: PublicEndOfService | None, *, requires_tfr: bool) -> None:
    """Reject explicit TFS when the employment requires TFR.

    Raises:
        InvalidInputError: TFS conflicts with the contract, hire date or option.
    """
    if regime is PublicEndOfService.TFS and requires_tfr:
        msg = (
            f"{_FIELD} is tfs, but the contract, hire date or pension option "
            f"requires TFR ({_SOURCE})"
        )
        raise InvalidInputError(msg, field=_FIELD, feature="inps_employee")


def with_public_regime(
    request: PeriodCalculationRequest, meta: CCNLMeta
) -> tuple[PeriodCalculationRequest, CalculationIssue | None]:
    """Validate the stated regime, or infer it for covered public staff.

    Returns:
        The effective request and any notice about the regime.

    Raises:
        InvalidInputError: A public regime was given for private employment,
            or TFS is incompatible with the known terms of the employment.
    """
    stated = request.public_end_of_service
    public = meta.tax_sector is TaxSector.PUBBLICA_AMMINISTRAZIONE
    if not public and stated is not None:
        msg = f"{_FIELD} is for the employees of the public administrations"
        raise InvalidInputError(msg, field=_FIELD, feature="inps_employee")
    if not public:
        return request, None
    period = request.employment_period
    hire = None if period is None else period.started_on
    fixed = isinstance(request.contract_type, FixedTerm | Apprentice)
    enrolled = isinstance(request.pension_fund, PensionFundEnrolment)
    new_hire = hire is not None and hire >= _CUTOFF
    _check_tfs(
        stated,
        requires_tfr=fixed or enrolled or (new_hire and not meta.public_law_employment),
    )
    if meta.public_tfr_administrator_varies and stated in {
        None,
        PublicEndOfService.TFR_EMPLOYER,
    }:
        return request, _notice(
            "public_tfr_administrator_varies",
            "Some employers under this agreement administer TFR themselves. "
            "The existing treatment is unchanged: no former TFS reduction or "
            "INPS end-of-service contribution is applied unless the caller "
            "states a regime at INPS.",
        )
    if stated is not None or meta.public_law_employment:
        return request, None
    requires_tfr = fixed or enrolled or new_hire
    if hire is None and not requires_tfr:
        return request, None
    regime = PublicEndOfService.TFR_INPS if requires_tfr else PublicEndOfService.TFS
    return replace(request, public_end_of_service=regime), _notice(
        "public_end_of_service_assumed",
        f"Assumed {regime.value} from the contract type, known hire date and "
        f"pension enrolment ({_SOURCE}). For an earlier permanent hire, TFS "
        f"assumes no option for TFR. State {_FIELD} to specify the actual regime.",
    )
