"""The share of a contractual fund the members of an association do not owe.

FASC (Logistica art. 66 c. 5): the firm pays 3.1%, "di cui lo 0,6% a titolo di
adesione contrattuale"; the nota a verbale of the FAI takes that 0.6% off its
members.  The firm states it with the option ``fund_association_share`` of the
CCNL (``EmployerProfile.options``); not stated, the whole rate is charged and
the run says so.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.option.models import (
    ASSOCIATION_SHARE,
    ASSOCIATION_SHARE_NOT_DUE,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.fund.health.models import ContractualFund

__all__ = ["ASSOCIATION_UNSTATED", "association_notice", "less_association_share"]

#: Code of the notice of a share charged as the firm states no membership.
ASSOCIATION_UNSTATED = "contractual_fund_association_share_unstated"


def less_association_share(
    fund: ContractualFund, options: Mapping[str, str]
) -> ContractualFund:
    """Return ``fund`` at the firm rate of the options stated.

    Args:
        fund: A fund of the CCNL.
        options: ``EmployerProfile.options``.

    Returns:
        ``fund`` with the ``association_share`` out of the rate of the firm
        when the firm states it is not due, else ``fund`` itself.
    """
    amount = fund.employer
    if (
        not fund.association_share
        or amount is None
        or amount.rate is None
        or options.get(ASSOCIATION_SHARE) != ASSOCIATION_SHARE_NOT_DUE
    ):
        return fund
    periods = tuple(
        period.model_copy(update={"value": value - fund.association_share})
        for period in amount.rate.periods
        if (value := period.value) is not None
    )
    rate = TimeSeries(periods=periods)
    return fund.model_copy(
        update={"employer": amount.model_copy(update={"rate": rate})}
    )


def association_notice(
    funds: tuple[ContractualFund, ...], options: Mapping[str, str]
) -> tuple[CalculationIssue, ...]:
    """Return the notices of the shares charged without a stated membership.

    Returns:
        One that does not block for each fund with an ``association_share``;
        none when the firm states the option.
    """
    if ASSOCIATION_SHARE in options:
        return ()
    return tuple(
        CalculationIssue(
            code=ASSOCIATION_UNSTATED,
            message=(
                f"{fund.code}: the firm is charged the whole rate; "
                f"{fund.association_share:.1%} of the pay is not due from the "
                "members of the association the CCNL names; state "
                f"EmployerProfile.options[{ASSOCIATION_SHARE!r}]"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact="options",
            capability="contractual_funds",
            blocks=False,
        )
        for fund in funds
        if fund.association_share
    )
