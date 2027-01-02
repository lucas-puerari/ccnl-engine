"""The share a harsh site adds to each quota of a trasferta."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.quota.models import TravelQuotas

_SERIES = TimeSeries(
    periods=(
        ValidityPeriod(
            valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(12)
        ),
    )
)
_QUOTAS = TravelQuotas(
    meal=_SERIES, overnight=_SERIES, harsh_site_increase=Decimal("0.10")
)


@pytest.mark.parametrize(
    ("harsh_site", "increase"), [(False, Decimal("0.10")), (True, None)]
)
def test_no_increase_without_both_conditions(
    harsh_site: bool, increase: Decimal | None
) -> None:
    """The amount is unchanged without a harsh site or a configured increase."""
    event = TravelAllowanceEvent(
        date(2026, 3, 2),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        harsh_site=harsh_site,
    )
    quotas = TravelQuotas(meal=_SERIES, overnight=_SERIES, harsh_site_increase=increase)

    assert quotas.raised(Decimal("46.86"), event) == Decimal("46.86")


def test_a_harsh_site_raises_the_amount_to_the_cent() -> None:
    """46.86 raised by 10% is 51.546, so 51.55."""
    event = TravelAllowanceEvent(
        date(2026, 3, 2),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        harsh_site=True,
    )

    assert _QUOTAS.raised(Decimal("46.86"), event) == Decimal("51.55")
