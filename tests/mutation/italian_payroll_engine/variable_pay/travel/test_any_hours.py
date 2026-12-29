"""A single daily band from zero hours pays any day, the hours unstated.

Quadri e impiegati agricoli art. 38 pays 15 EUR a day of trasferta with no
hour condition: the event need not state ``hours_away``.  Any other band
layout (a threshold, an upper limit, several spans, mission-duration
bands) still reads the hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.quotas import band_hours

_AMOUNT = TimeSeries.model_validate({
    "periods": [{"valid_from": "2024-01-01", "valid_until": None, "value": "15"}]
})
_EVENT = TravelAllowanceEvent(
    event_date=date(2026, 3, 10),
    days=1,
    outside_municipality=True,
    meals_lodging="none",
)


def _band(
    start: str, until: str | None = None, *, exclusive: bool = False
) -> TravelAllowanceBand:
    return TravelAllowanceBand(
        hours_from=Decimal(start),
        hours_until=None if until is None else Decimal(until),
        hours_from_exclusive=exclusive,
        italy=_AMOUNT,
        abroad=_AMOUNT,
    )


def test_one_open_band_from_zero_needs_no_hours() -> None:
    """Hours unstated read as zero, inside the only band."""
    rules = CcnlTravelAllowance(bands=(_band("0"),))
    assert rules.any_hours
    assert band_hours(_EVENT, rules) == 0


@pytest.mark.parametrize(
    "rules",
    [
        CcnlTravelAllowance(bands=(_band("6"),)),
        CcnlTravelAllowance(bands=(_band("0", exclusive=True),)),
        CcnlTravelAllowance(bands=(_band("0", "8"),)),
        CcnlTravelAllowance(bands=(_band("0", "8"), _band("8"))),
        CcnlTravelAllowance(bands=(_band("0"),), mission_duration=True),
    ],
    ids=["threshold", "exclusive", "upper-limit", "two-bands", "mission"],
)
def test_other_bands_need_the_hours(rules: CcnlTravelAllowance) -> None:
    """Without hours the band cannot be chosen."""
    assert not rules.any_hours
    with pytest.raises(MissingRuleError):
        band_hours(_EVENT, rules)
