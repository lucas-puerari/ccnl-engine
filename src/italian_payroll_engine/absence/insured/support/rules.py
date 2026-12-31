"""Compare ordinary fund support with general wage-guarantee treatment."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.absence.insured.support.inputs import WageSupportEvent
    from italian_payroll_engine.absence.insured.support.models import SupportLimits
    from italian_payroll_engine.absence.insured.weather.models import WageGuaranteeRates


def support_pay(
    claim: WageSupportEvent,
    rate: Decimal,
    limits: SupportLimits,
    general: WageGuaranteeRates,
) -> Decimal:
    """Return the greater payable amount, before tax, on the lost hours.

    Prorate the monthly ceilings to the hours of the claim. The statutory
    reduction applies to the general comparator, not to the fund benefit.

    Returns:
        The rounded higher amount of the two treatments.
    """
    share = claim.hours / claim.scheduled_hours
    lost = claim.reference_hourly_pay * claim.hours
    fund = min(lost * rate, limits.maximum(claim.reference_monthly_pay) * share)
    floor = min(lost * general.rate, limits.general_maximum * share)
    return money(max(fund, floor * (1 - general.worker_share)))
