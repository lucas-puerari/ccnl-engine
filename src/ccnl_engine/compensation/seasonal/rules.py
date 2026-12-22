"""The seasonal supplement in the pay chain of a fixed-term worker.

Pubblici esercizi art. 95 raises the "retribuzione" of a fixed-term worker
of a seasonal business (art. 89 c. 1: "uno o più periodi di chiusura al
pubblico") by a share set by the length of the engagement.  The share is
taken on every element of the monthly pay chain (base, seniority and
allowances) and joins the chain as one more element: a raised pay, it is
paid with the extra months and counts in the INPS and TFR bases and in the
monthly pay of the indemnities.  The length is the one agreed, from the hire
to ``FixedTerm.term_ends_on``: a month is a calendar month, so a contract of
one month and some days is in the band up to two months.  The sub-sectors
whose special part leaves art. 95 out (art. 240 c. 3: the stabilimenti
balneari) are not paid it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.allowance.models import Allowance
from ccnl_engine.employer.option.models import SEASONAL, SEASONAL_SEASONAL
from ccnl_engine.employer.option.rules import option_choice
from ccnl_engine.employment.fixed_term.inputs import NaspiExclusion
from ccnl_engine.employment.inputs import FixedTerm
from ccnl_engine.errors import MissingRequiredFactError
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.termination.notice.rules import add_months

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.seasonal.models import SeasonalSupplement
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "SEASONAL_SUPPLEMENT",
    "engagement_rate",
    "seasonal_worker",
    "with_seasonal_supplement",
]

#: Code of the supplement in the chain.
SEASONAL_SUPPLEMENT = "MAGGIORAZIONE_STAGIONALE"
_DAY = timedelta(days=1)


def seasonal_worker(ccnl: CCNL, contract: object, options: Mapping[str, str]) -> bool:
    """Return whether the worker is a seasonal one of a seasonal business.

    Pubblici esercizi art. 89: the business closes to the public in the year
    (c. 1, option ``seasonal_business``) and the term is for the activities
    of DPR 1525/1963 (c. 2, ``FixedTerm.naspi_exclusion`` seasonal).

    Returns:
        ``True`` when both facts are stated.
    """
    if (
        not isinstance(contract, FixedTerm)
        or contract.naspi_exclusion is not NaspiExclusion.SEASONAL
    ):
        return False
    declared = ccnl.parameters.employer_options
    return option_choice(declared, options, SEASONAL) == SEASONAL_SEASONAL


def engagement_rate(rule: SeasonalSupplement, hired_on: date, term: date) -> Decimal:
    """Return the share of the band of an engagement from ``hired_on`` to ``term``.

    Returns:
        The rate of the first band whose months, counted from the hire, end
        on or after ``term``; the open-ended band's otherwise.
    """
    for band in rule.bands:
        months = band.up_to_months
        if months is None or term <= add_months(hired_on, months) - _DAY:
            return band.rate
    return rule.bands[-1].rate  # pragma: no cover - the last band is open-ended


def _element(amount: Decimal, rate: Decimal) -> Allowance:
    return Allowance.model_validate({
        "code": SEASONAL_SUPPLEMENT,
        "description": f"Seasonal fixed-term supplement ({rate:%})",
        "monthly": {
            "periods": [
                {"valid_from": "2000-01-01", "valid_until": None, "value": amount}
            ]
        },
    })


def with_seasonal_supplement(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest
) -> MonthlyPayChain:
    """Return ``chain`` with the seasonal supplement of the worker, if owed.

    Returns:
        ``chain`` with one more element, the rate of the engagement on its
        base, seniority and allowances, for a fixed-term worker of a
        seasonal business of a CCNL with the supplement, outside the
        sub-sectors it excludes; ``chain`` otherwise.

    Raises:
        MissingRequiredFactError: When the supplement is owed and the hire
            or the agreed term is not stated.
    """
    rule = ccnl.parameters.seasonal_supplement
    contract = request.contract_type
    if (
        rule is None
        or not isinstance(contract, FixedTerm)
        or request.employer.subsector in rule.excluded_subsectors
    ):
        return chain
    declared = ccnl.parameters.employer_options
    if option_choice(declared, request.employer.options, SEASONAL) != SEASONAL_SEASONAL:
        return chain
    period = request.employment_period
    if period is None or contract.term_ends_on is None:
        msg = (
            "the seasonal supplement of a fixed-term worker of a seasonal "
            "business is set by the length of the engagement: state "
            "Employment.employment_period and FixedTerm.term_ends_on"
        )
        raise MissingRequiredFactError(
            msg,
            feature="base_salary",
            remediation="State the hire and the agreed term of the contract.",
        )
    rate = engagement_rate(rule, period.started_on, contract.term_ends_on)
    elements = chain.base + chain.seniority + chain.allowances_total
    amount = money(elements * rate)
    return replace(
        chain, allowances=(*chain.allowances, (_element(amount, rate), amount))
    )
