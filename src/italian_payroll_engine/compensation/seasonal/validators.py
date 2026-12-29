"""The notice of a seasonal worker whose business is not stated seasonal.

Pubblici esercizi pays the seasonal fixed term of a seasonal business more:
the supplement of art. 95 and, past the agreed term, the ratei in 26ths of
art. 127 c. 3.  Both need the employer option ``seasonal_business``; left
unstated, the run takes the default of the CCNL, an ordinary business, and
says so.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.rest_extension.rules import extended
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.option.models import SEASONAL
from italian_payroll_engine.employer.option.rules import OPTIONS_FACT
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "SEASONAL_RATE_EXCLUDED",
    "SEASONAL_UNSTATED",
    "seasonal_business_issue",
    "seasonal_rate_excluded_issue",
]

#: Code of the notice of a rate stated in a sub-sector without the supplement.
SEASONAL_RATE_EXCLUDED = "seasonal_rate_excluded"
#: Code of the notice of an option not stated.
SEASONAL_UNSTATED = f"option_{SEASONAL}_unstated"


def _left_out(ctx: RunContext) -> list[str]:
    """Return what the default takes from the worker of the run.

    Returns:
        The supplement the CCNL pays by the engagement in the employer's
        sub-sector and the ratei of the extended term, those that apply.
    """
    request, ccnl = ctx.request, ctx.contract.ccnl
    supplement = ccnl.parameters.seasonal_supplement
    rules = ccnl.work_rules
    times = None if rules is None else rules.time_supplements
    left = []
    if (
        supplement is not None
        and supplement.bands_of(request.employer.subsector)
        and request.employer.subsector not in supplement.excluded_subsectors
    ):
        left.append("the supplement of the seasonal pay")
    if (
        times is not None
        and times.rest_extension_26ths is not None
        and extended(request.contract_type, request.employment_period)
    ):
        left.append("the ratei in 26ths of the days past the agreed term")
    return left


def seasonal_business_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a seasonal contract in a business not described.

    Returns:
        A provisional notice that does not block the payment, naming what the
        default leaves out, for a seasonal fixed term
        (``FixedTerm.naspi_exclusion``) whose employer does not state the
        option ``seasonal_business``; ``None`` when nothing is left out.
    """
    contract = ctx.request.contract_type
    if (
        not isinstance(contract, FixedTerm)
        or contract.naspi_exclusion is not NaspiExclusion.SEASONAL
        or SEASONAL in ctx.request.employer.options
    ):
        return None
    left = _left_out(ctx)
    if not left:
        return None
    return CalculationIssue(
        code=SEASONAL_UNSTATED,
        capability="base_salary",
        message=(
            "the contract is seasonal and the employer does not state whether "
            "its business closes to the public in the year: the amounts shown "
            f"take an ordinary business, without {' and '.join(left)}; state "
            f"EmployerProfile.options[{SEASONAL!r}] (ordinary, seasonal)"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=OPTIONS_FACT,
        blocks=False,
    )


def seasonal_rate_excluded_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a seasonal rate the sub-sector is not paid.

    Returns:
        A provisional notice that does not block, when the employer states a
        rate above zero in a sub-sector the supplement excludes (Pubblici
        esercizi art. 240 c. 3: the balneari); ``None`` otherwise.
    """
    employer = ctx.request.employer
    supplement = ctx.contract.ccnl.parameters.seasonal_supplement
    if (
        supplement is None
        or not employer.seasonal_rate
        or employer.subsector not in supplement.excluded_subsectors
    ):
        return None
    return CalculationIssue(
        code=SEASONAL_RATE_EXCLUDED,
        capability="base_salary",
        message=(
            "the CCNL leaves the seasonal supplement out of the sub-sector "
            f"{employer.subsector}: the EmployerProfile.seasonal_rate stated is "
            "not paid; state a supplement a territorial agreement owes to this "
            "sub-sector as a second-level element"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="seasonal_rate",
        blocks=False,
    )
