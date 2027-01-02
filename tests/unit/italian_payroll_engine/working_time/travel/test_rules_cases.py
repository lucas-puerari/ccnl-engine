"""Which amount a day of trasferta takes: thresholds, discounts and places."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.quota.models import TravelQuotas
from italian_payroll_engine.working_time.travel.rules import (
    band_hours,
    band_series,
    fixed_amount,
    quota_amount,
    share_amount,
)
from italian_payroll_engine.working_time.travel.share.models import (
    DayTripAmounts,
    MissionQuotas,
    TravelDailyShare,
)

_DAY = date(2026, 3, 10)
_RULESET = "ccnl-of-the-test"


def _series(amount: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(amount)
    )
    return TimeSeries(periods=(period,))


def _event(**facts: Any) -> TravelAllowanceEvent:  # noqa: ANN401
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,
    )


def _share(**fields: Any) -> TravelDailyShare:  # noqa: ANN401
    fields.setdefault("rate", Decimal("0.2"))
    return TravelDailyShare(base="pay", **fields)


@pytest.mark.parametrize(("hours", "amount"), [("8", "0"), ("8.5", "12")])
def test_meal_quotas_need_more_than_the_hours_of_the_ccnl(
    hours: str, amount: str
) -> None:
    """A day of exactly 8 hours away is not past them."""
    quotas = TravelQuotas(
        meal=_series("12"), overnight=_series("40"), above_hours=Decimal(8)
    )
    event = _event(hours_away=Decimal(hours), meals=1, overnight=False)

    assert quota_amount(event, quotas, _RULESET) == Decimal(amount)


def test_meal_quotas_past_some_hours_need_them() -> None:
    """The caller is told which fact is missing."""
    quotas = TravelQuotas(
        meal=_series("12"), overnight=_series("40"), above_hours=Decimal(8)
    )

    with pytest.raises(MissingRuleError, match="the hours of service away"):
        quota_amount(_event(meals=1, overnight=False), quotas, _RULESET)


@pytest.mark.parametrize(
    ("meals", "overnight", "amount"),
    [(2, True, "50"), (1, True, "52"), (2, False, "24")],
)
def test_the_whole_trasferta_takes_two_meals_and_a_night(
    *, meals: int, overnight: bool, amount: str
) -> None:
    """Else each meal and the night at their quotas."""
    quotas = TravelQuotas(
        meal=_series("12"), overnight=_series("40"), whole=_series("50")
    )

    event = _event(meals=meals, overnight=overnight)

    assert quota_amount(event, quotas, _RULESET) == Decimal(amount)


@pytest.mark.parametrize(("agreed", "amount"), [(True, "0"), (False, "20.00")])
def test_travel_agreed_at_hiring_may_take_no_diaria(
    *, agreed: bool, amount: str
) -> None:
    """A fifth of 2,600 over 26 is 20."""
    share = _share(hiring_letter_exempts=True)

    paid = share_amount(_event(agreed_at_hiring=agreed), share, Decimal(2600))

    assert paid == Decimal(amount)


def test_the_hiring_letter_must_be_stated_where_it_matters() -> None:
    """The diaria depends on it."""
    share = _share(hiring_letter_exempts=True)

    with pytest.raises(MissingRuleError) as error:
        share_amount(_event(), share, Decimal(2600))

    assert error.value.remediation == "Pass TravelAllowanceEvent.agreed_at_hiring."
    assert "depends on whether the hiring letter provides for it, and" in str(
        error.value
    )


def test_the_diaria_is_paid_once_per_quota_of_the_mission() -> None:
    """40 hours past 12 begin two spans of 24: twice 100."""
    share = _share(
        rate=Decimal(1), mission_quotas=MissionQuotas(from_hours=Decimal(12))
    )

    paid = share_amount(_event(mission_hours=Decimal(40)), share, Decimal(2600))

    assert paid == Decimal("200.00")


@pytest.mark.parametrize(
    ("rule", "overnight", "amount"),
    [
        # 20 less a quarter without an overnight stay.
        ({"no_overnight_discount": Decimal("0.25")}, False, "15.00"),
        ({"no_overnight_discount": Decimal("0.25")}, True, "20.00"),
        # A fifth of 2,600 - 260 over 26.
        ({"no_overnight_deduction": Decimal(260)}, False, "18.00"),
        ({"no_overnight_deduction": Decimal(260)}, True, "20.00"),
    ],
)
def test_a_day_without_an_overnight_stay_is_paid_less(
    rule: dict[str, Any], *, overnight: bool, amount: str
) -> None:
    """On the diaria, or on the pay it is a share of."""
    paid = share_amount(_event(overnight=overnight), _share(**rule), Decimal(2600))

    assert paid == Decimal(amount)


def _band(**fields: Any) -> TravelAllowanceBand:  # noqa: ANN401
    return TravelAllowanceBand(hours_from=Decimal(0), italy=_series("9"), **fields)


def test_bands_by_distance_are_read_on_the_kilometres() -> None:
    """The hours away play no part."""
    rules = CcnlTravelAllowance(bands=(_band(),), bands_by_distance=True)

    event = _event(distance_km=Decimal(75), hours_away=Decimal(9))

    assert band_hours(event, rules) == Decimal(75)
    with pytest.raises(MissingRuleError, match="the kilometres of the trip"):
        band_hours(_event(hours_away=Decimal(9)), rules)


def test_a_trasferta_abroad_takes_the_amounts_abroad() -> None:
    """When the band sets them."""
    band = _band(abroad=_series("15"))

    assert band_series(band, _event(abroad=True)) == band.abroad
    assert band_series(band, _event()) == band.italy


def test_a_day_trip_takes_the_amount_of_the_level() -> None:
    """Read before the bands and the share of the pay."""
    amounts = DayTripAmounts(
        whole=Decimal(30), after_month=Decimal(21), reduced=Decimal(12)
    )
    share = _share(
        day_trip_levels={"C": amounts},
        partial_from_hours=Decimal(12),
        partial_rate=Decimal("0.1"),
    )
    rules = CcnlTravelAllowance(daily_share=share)
    event = _event(overnight=False, hours_away=Decimal(13))

    assert fixed_amount(event, rules, _RULESET, "C") == Decimal(30)
    assert fixed_amount(event, rules, _RULESET, "D") is None


@pytest.mark.parametrize(("hours", "amount"), [("4.5", "0"), ("5", "9")])
def test_board_in_kind_pays_the_band_of_the_hours(hours: str, amount: str) -> None:
    """Nothing below the first band."""
    band = TravelAllowanceBand(hours_from=Decimal(5), italy=_series("9"))
    quotas = TravelQuotas(
        meal=_series("12"), overnight=_series("40"), in_kind_bands=(band,)
    )
    event = _event(board_in_kind=True, hours_away=Decimal(hours))

    assert quota_amount(event, quotas, _RULESET) == Decimal(amount)
