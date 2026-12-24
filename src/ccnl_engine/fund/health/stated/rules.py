"""The funds of a run with the rates the employer states for them."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.fund.health.models import FundAmount

if TYPE_CHECKING:
    from collections.abc import Mapping
    from decimal import Decimal

    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.fund.health.stated.inputs import FundRate

__all__ = ["RATE_UNSTATED", "with_stated_rates"]

#: Code of the notice of a fund the employer names without its rate.
RATE_UNSTATED = "contractual_fund_rate_unknown"
_FACT = "fund_rates"


def _amount(rate: Decimal) -> FundAmount:
    period = ValidityPeriod(valid_from=date.min, valid_until=None, value=rate)
    return FundAmount(rate=TimeSeries(periods=(period,)))


def with_stated_rates(
    funds: tuple[ContractualFund, ...], rates: Mapping[str, FundRate]
) -> tuple[tuple[ContractualFund, ...], tuple[CalculationIssue, ...]]:
    """Give each fund without a measure of its own the rate stated for it.

    Args:
        funds: The funds the run pays or replaces with their element.
        rates: ``EmployerProfile.fund_rates``.

    Returns:
        The funds that have a measure, and a provisional, non-blocking notice
        of those left out as their rate is not stated.

    Raises:
        InvalidInputError: When a rate is stated for a fund whose amount the
            CCNL prints.
    """
    ready: list[ContractualFund] = []
    unrated: list[str] = []
    for fund in funds:
        rate = rates.get(fund.code)
        if fund.employer is not None:
            if rate is not None:
                msg = f"the CCNL prints the amount of {fund.code}: state no rate"
                raise InvalidInputError(
                    msg, field="EmployerProfile.fund_rates", feature="employer"
                )
            ready.append(fund)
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
