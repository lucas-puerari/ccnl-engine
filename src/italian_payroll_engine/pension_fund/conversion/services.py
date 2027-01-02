"""Seniority increments converted into pension fund contributions.

Previambiente art. 65 lett. A) bis: a new hire may opt for "la conversione
del trattamento degli aumenti periodici di anzianità [...] in misure
contributive"; the increments are no longer paid, and the employer pays the
fund "l'importo mensile corrispondente all'aumento periodico [...]
maggiorato del 10% e riproporzionato su 12 mensilità", which is "non [...]
computat[o] ad alcun effetto [...] ivi compreso il TFR".  A worker already
in service may ask for it on the increments still to mature (c. 6): those
"maturati alla data di presentazione della richiesta" stay in the pay
"in cifra fissa non assorbibile", and c. 7 converts none of them.

Elettrici arts. 39 and 46: for the workers hired from 1 January 2020 the
"misure periodiche di sostegno al sistema di previdenza complementare", one
a year up to ten, take the place of the increments, unless they opt for
these (c. 6).  A worker hired before may ask for them (c. 7): the increments
matured stay in the pay, the years count from the last one, and "non
spettano le misure periodiche per gli anni di anzianità di servizio che
hanno già dato titolo alla percezione degli aumenti biennali".
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pension_fund.enrolment.rules import fund_of
from italian_payroll_engine.pension_fund.inputs import (
    PENSION_FEATURE,
    PensionFundEnrolment,
)
from italian_payroll_engine.seniority.maturation.rules import (
    cycle_paid_months,
    next_january_months,
    seniority_months_at,
)
from italian_payroll_engine.seniority.rules import seniority_maximum

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.fund.models import SeniorityConversion
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.seniority.models import SeniorityIncrements

__all__ = ["converted_seniority", "kept_seniority_months", "seniority_conversion"]

_ZERO = Decimal(0)
_DAY = timedelta(days=1)


def seniority_conversion(
    ccnl: CCNL, request: PeriodCalculationRequest
) -> SeniorityConversion | None:
    """Return the conversion of the worker's increments, if any.

    Returns:
        The conversion the worker opted for, or the one the fund makes the
        rule for the hiring; ``None`` when the increments stay in the pay.

    Raises:
        InvalidInputError: When the worker opted and the fund has none, or
            was hired before the rule and states no day of the request.
    """
    enrolment = request.pension_fund
    if (
        not isinstance(enrolment, PensionFundEnrolment)
        or enrolment.seniority_to_fund is False
    ):
        return None
    conversion = fund_of(ccnl, enrolment.fund_code).seniority_conversion
    by_rule = conversion is not None and _is_the_rule(conversion, request)
    if enrolment.seniority_to_fund is None:
        return conversion if by_rule else None
    if conversion is None:
        msg = (
            f"pension fund {enrolment.fund_code} converts no seniority "
            "increment: seniority_to_fund must be False"
        )
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    asked_on = enrolment.seniority_converted_on
    if conversion.hired_from is not None and not by_rule and asked_on is None:
        msg = (
            f"a worker hired before {conversion.hired_from} keeps the seniority "
            f"increments matured before the request to {enrolment.fund_code}: "
            "state PensionFundEnrolment.seniority_converted_on"
        )
        raise InvalidInputError(msg, feature=PENSION_FEATURE)
    return conversion


def _is_the_rule(
    conversion: SeniorityConversion, request: PeriodCalculationRequest
) -> bool:
    """Return whether the worker was hired when the conversion was the rule.

    Returns:
        Whether the hiring, or the start of the recognised service when the
        request states no hiring, is not before ``hired_from``.
    """
    start = conversion.hired_from
    if start is None:
        return False
    if request.employment_period is not None:
        return request.employment_period.started_on >= start
    fact = request.seniority
    return fact is not None and fact.service_months_on(start - _DAY) is None


def kept_seniority_months(request: PeriodCalculationRequest) -> int:
    """Return the months of service whose increments stay in the pay.

    Returns:
        The months completed on the date of the request of a worker already
        in service; zero for a new hire or an unknown seniority.
    """
    enrolment = request.pension_fund
    day = (
        enrolment.seniority_converted_on
        if isinstance(enrolment, PensionFundEnrolment)
        else None
    )
    if day is None or request.seniority is None:
        return 0
    return request.seniority.months_at(day)


def kept_cycle_months(
    request: PeriodCalculationRequest, rules: SeniorityIncrements
) -> int:
    """Find the service already awarded at the date of the fund election.

    Returns:
        The January clock at the election, or zero with no prior award date.
    """
    enrolment, fact = request.pension_fund, request.seniority
    if not isinstance(enrolment, PensionFundEnrolment) or fact is None:
        return 0
    day = enrolment.seniority_converted_on
    if day is None:
        return 0
    return next_january_months(
        fact,
        day,
        fact.months_in_month(day.year, day.month),
        cycle=rules.january_cycle,
        cadence_months=rules.cadence_months,
    )


def converted_seniority(ctx: RunContext) -> Decimal:
    """Return the monthly amount the converted increments pay the fund.

    Returns:
        The increments matured after the request (months of service over
        the cadence of the CCNL, within the maximum of the CCNL, less those
        kept in the pay, at most the maximum of the conversion) times the
        amount of the level; zero without a conversion or a known seniority.
        A conversion with its own cadence counts from the last increment
        kept, whose months take their amounts off the maximum.
    """
    contract = ctx.contract
    conversion = seniority_conversion(contract.ccnl, ctx.request)
    day = contract.tctx.competence
    fact = ctx.request.seniority
    months = seniority_months_at(fact, day)
    series = (
        None if conversion is None else conversion.by_level.get(contract.level.code)
    )
    if conversion is None or months is None or series is None:
        return _ZERO
    rules = contract.ccnl.parameters.seniority_increments
    most = seniority_maximum(rules, contract.level.code, ctx.worker_category)
    if (cycle := rules.january_cycle) is not None and fact is not None:
        cadence = rules.cadence_months
        awarded = next_january_months(
            fact, day, months, cycle=cycle, cadence_months=cadence
        )
        kept_months = kept_cycle_months(ctx.request, rules)
        moved = cycle_paid_months(cycle, awarded, cadence, most) - cycle_paid_months(
            cycle, kept_months, cadence, most
        )
        return money(series.value_at(day) * max(0, moved) / cadence)
    kept = min(kept_seniority_months(ctx.request) // rules.cadence_months, most)
    own = conversion.cadence_months
    if own is None:
        matured = min(months // rules.cadence_months, most)
        count = min(max(matured - kept, 0), conversion.maximum_count)
    else:
        taken = kept * rules.cadence_months
        left = conversion.maximum_count - taken // own
        count = max(min((months - taken) // own, left), 0)
    return series.value_at(day) * count
