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

Turismo arts. 209 and 260 leave the shares to the territorial agreements: the
employer states the one of its own (``EmployerProfile.seasonal_rate``), taken
on the same elements.  It is paid to the seasonal staff of a seasonal
business (c. 1) and to the staff hired in the season by a business open all
year in a seaside or climatic place (c. 3).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.employer.option.models import SEASONAL, SEASONAL_SEASONAL
from italian_payroll_engine.employer.option.rules import option_choice
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.termination.notice.rules import add_months

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.seasonal.models import SeasonalSupplement
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "SEASONAL_SUPPLEMENT",
    "engagement_rate",
    "seasonal_business",
    "seasonal_engagement",
    "seasonal_worker",
    "with_seasonal_supplement",
]

#: Code of the supplement in the chain.
SEASONAL_SUPPLEMENT = "MAGGIORAZIONE_STAGIONALE"
_DAY = timedelta(days=1)
_ZERO = Decimal(0)
#: Reasons of a fixed term that is not for the season.
_NOT_SEASONAL = frozenset({NaspiExclusion.REPLACEMENT, NaspiExclusion.SHORT_SERVICE})


def seasonal_business(ccnl: CCNL, options: Mapping[str, str]) -> bool:
    """Return whether the employer is a seasonal business.

    Returns:
        ``True`` when the option ``seasonal_business``, stated or by the
        CCNL default, is ``seasonal``.
    """
    declared = ccnl.parameters.employer_options
    return option_choice(declared, options, SEASONAL) == SEASONAL_SEASONAL


def seasonal_engagement(ccnl: CCNL, request: PeriodCalculationRequest) -> bool:
    """Return whether the worker is hired for the season (Turismo art. 209).

    Returns:
        ``True`` for a fixed term stated seasonal
        (``FixedTerm.naspi_exclusion``) or for a peak of the year
        (``peak_period``), and for any other fixed term of a seasonal
        business but a replacement and a service of up to three days.
    """
    contract = request.contract_type
    if not isinstance(contract, FixedTerm):
        return False
    if contract.naspi_exclusion is NaspiExclusion.SEASONAL or contract.peak_period:
        return True
    return (
        seasonal_business(ccnl, request.employer.options)
        and contract.naspi_exclusion not in _NOT_SEASONAL
    )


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
    return seasonal_business(ccnl, options)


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
        ``chain`` with one more element, the rate of the engagement or of
        the territorial agreement on its base, seniority and allowances,
        for a worker the supplement of the CCNL covers; ``chain`` otherwise,
        also in the sub-sectors the supplement excludes.
    """
    rule = ccnl.parameters.seasonal_supplement
    if rule is None or request.employer.subsector in rule.excluded_subsectors:
        return chain
    rate = _rate(rule, ccnl, request)
    if not rate:
        return chain
    elements = chain.base + chain.seniority + chain.allowances_total
    amount = money(elements * rate)
    return replace(
        chain, allowances=(*chain.allowances, (_element(amount, rate), amount))
    )


def _rate(
    rule: SeasonalSupplement, ccnl: CCNL, request: PeriodCalculationRequest
) -> Decimal:
    """Return the share the worker is paid, zero when none is owed or stated.

    Returns:
        Without bands in the sub-sector, the stated rate of a worker hired for
        the season; with bands, the higher of the band and the stated rate ("condizioni
        di miglior favore [...] degli Accordi Integrativi provinciali",
        Pubblici esercizi art. 95) of a fixed term of a seasonal business.

    Raises:
        MissingRequiredFactError: When a band is owed and the hire or the
            agreed term is not stated.
    """
    stated = request.employer.seasonal_rate or _ZERO
    if not rule.bands_of(request.employer.subsector):
        return stated if seasonal_engagement(ccnl, request) else _ZERO
    contract = request.contract_type
    if not isinstance(contract, FixedTerm) or not seasonal_business(
        ccnl, request.employer.options
    ):
        return _ZERO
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
    band = engagement_rate(rule, period.started_on, contract.term_ends_on)
    return max(band, stated)
