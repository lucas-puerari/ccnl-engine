"""The funds of a run with the rates the employer states for them."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.association.rules import less_association_share
from italian_payroll_engine.fund.health.models import FundAmount

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.fund.health.models import ContractualFund

__all__ = ["RATE_UNSTATED", "with_stated_rates"]

#: Code of the notice of a fund the employer names without its rate.
RATE_UNSTATED = "contractual_fund_rate_unknown"
_FACT = "fund_rates"


def _amount(rate: Decimal) -> FundAmount:
    period = ValidityPeriod(valid_from=date.min, valid_until=None, value=rate)
    return FundAmount(rate=TimeSeries(periods=(period,)))


def with_stated_rates(
    funds: tuple[ContractualFund, ...], employer: EmployerProfile
) -> tuple[tuple[ContractualFund, ...], tuple[CalculationIssue, ...]]:
    """Give each fund without a measure of its own the rate stated for it.

    Args:
        funds: The funds the run pays or replaces with their element.
        employer: The employer, with its ``fund_rates`` and its ``options``.

    Returns:
        The funds that have a measure, less the share a member of an
        association does not owe, and a provisional, non-blocking notice
        of those left out as their rate is not stated.

    Raises:
        InvalidInputError: When a rate is stated for a fund whose amount the
            CCNL prints.
    """
    ready: list[ContractualFund] = []
    unrated: list[str] = []
    for fund in funds:
        rate = employer.fund_rates.get(fund.code)
        if fund.employer is not None:
            if rate is not None:
                msg = f"the CCNL prints the amount of {fund.code}: state no rate"
                raise InvalidInputError(
                    msg, field="EmployerProfile.fund_rates", feature="employer"
                )
            ready.append(less_association_share(fund, employer.options))
        elif rate is None:
            unrated.append(fund.code)
        else:
            measure = {
                "employer": _amount(rate.employer),
                "employee": _amount(rate.worker),
                "rate_base": rate.base.value,
            }
            ready.append(fund.model_copy(update=measure))
    if not unrated:
        return tuple(ready), ()
    return tuple(ready), (
        CalculationIssue(
            code=RATE_UNSTATED,
            message=(
                f"the CCNL prints no rate of {', '.join(unrated)}, which the "
                "employer names: nothing is posted; state the rate and the base "
                "of the agreement it applies in EmployerProfile.fund_rates"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact=_FACT,
            capability="contractual_funds",
            blocks=False,
        ),
    )
