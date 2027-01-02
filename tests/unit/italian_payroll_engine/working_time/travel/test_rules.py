"""The daily trasferta by meals and lodging, in kind, by bands or by a share.

A rule asked before it starts names the ruleset and the feature; a fact the
event leaves out is named with its date, so the caller can supply it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.models import (
    CcnlTravelAllowance,
    TravelMealDay,
)
from italian_payroll_engine.working_time.travel.quota.models import TravelQuotas
from italian_payroll_engine.working_time.travel.rules import (
    _second_day_amount,
    band_hours,
    band_series,
    fixed_amount,
    overnight_amount,
    quota_amount,
    share_amount,
    short_mission,
)
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

if TYPE_CHECKING:
    from collections.abc import Callable

_DAY = date(2026, 3, 10)
_LATER = date(2027, 1, 1)
_RULESET = "ccnl-of-the-test"


def _series(amount: str, start: date = date(2020, 1, 1)) -> TimeSeries:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal(amount))
    return TimeSeries(periods=(period,))


def _event(**facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


def _quotas(start: date = date(2020, 1, 1), **rules: object) -> TravelQuotas:
    return TravelQuotas(
        meal=_series("12", start),
        overnight=_series("40", start),
        **rules,  # type: ignore[arg-type]
    )


def _in_kind_quotas(start: date = date(2020, 1, 1)) -> TravelQuotas:
    band = TravelAllowanceBand(hours_from=Decimal(0), italy=_series("9", start))
    return _quotas(start, in_kind_bands=(band,))


def _second_day_share() -> TravelDailyShare:
    return TravelDailyShare(
        base="pay",
        rate=Decimal("0.4"),
        day_trip_hour_rate=Decimal("0.1"),
        day_trip_hour_divisor=Decimal(100),
        second_day_hour_rate=Decimal("0.2"),
    )


def test_second_day_hourly_share_multiplies_worked_hours() -> None:
    """The extra is 0.2 x 2000 x 3 / 100 = 12 euros."""
    event = _event(
        overnight=True, mission_days=2, mission_day=2, worked_hours=Decimal(3)
    )

    assert _second_day_amount(event, _second_day_share(), Decimal(2000)) == Decimal(12)
    # The daily share is 0.4 x 2000 / 26; adding 12 gives 42.77 after rounding.
    assert share_amount(event, _second_day_share(), Decimal(2000)) == Decimal("42.77")


@pytest.mark.parametrize(
    ("mission_days", "mission_day", "second_day_rate"),
    [
        pytest.param(2, 1, Decimal("0.2"), id="first-day"),
        pytest.param(3, 2, Decimal("0.2"), id="longer-mission"),
        pytest.param(2, 2, None, id="no-hourly-extra"),
    ],
)
def test_overnight_mission_pays_no_hourly_extra_outside_the_second_day_rule(
    mission_days: int, mission_day: int, second_day_rate: Decimal | None
) -> None:
    """The extra needs a rate and the second and final day of a two-day mission."""
    share = TravelDailyShare(
        base="pay",
        rate=Decimal("0.4"),
        day_trip_hour_rate=Decimal("0.1"),
        day_trip_hour_divisor=Decimal(100),
        second_day_hour_rate=second_day_rate,
    )
    event = _event(
        overnight=True,
        mission_days=mission_days,
        mission_day=mission_day,
        worked_hours=Decimal(3),
    )

    assert _second_day_amount(event, share, Decimal(2000)) == Decimal(0)


def test_second_day_requires_worked_hours() -> None:
    """The second day's extra cannot be calculated without the hours worked."""
    event = _event(overnight=True, mission_days=2, mission_day=2)

    with pytest.raises(MissingRuleError) as raised:
        _second_day_amount(event, _second_day_share(), Decimal(2000))

    assert raised.value.as_of == _DAY
    assert raised.value.remediation == "Pass TravelAllowanceEvent.worked_hours."
    assert "depends on the hours worked on the second day, and" in str(raised.value)


def test_abroad_two_meals_and_a_night_take_the_quotas_abroad() -> None:
    """2 x 20 + 60 = 100: the whole trasferta of 70 is the one in Italy."""
    quotas = _quotas(
        whole=_series("70"),
        abroad_meal=_series("20"),
        abroad_overnight=_series("60"),
    )
    event = _event(abroad=True, meals=2, overnight=True)

    assert quota_amount(event, quotas, _RULESET) == Decimal("100.00")


@pytest.mark.parametrize(
    ("rules", "event"),
    [
        (
            CcnlTravelAllowance(quotas=_quotas(_LATER)),
            _event(meals=1, overnight=False),
        ),
        (
            CcnlTravelAllowance(quotas=_in_kind_quotas(_LATER)),
            _event(board_in_kind=True, hours_away=Decimal(10)),
        ),
        (
            CcnlTravelAllowance(
                bands=(
                    TravelAllowanceBand(hours_from=Decimal(0), italy=_series("10")),
                ),
                overnight=_series("30", _LATER),
            ),
            _event(overnight=True),
        ),
        (
            CcnlTravelAllowance(
                meal_day=TravelMealDay(
                    half_day=_series("1.50", _LATER),
                    whole_day=_series("2", _LATER),
                )
            ),
            _event(overnight=False, meals=1),
        ),
    ],
    ids=["quotas", "in-kind-band", "overnight", "meal-day"],
)
def test_an_amount_read_before_it_starts_names_the_ccnl(
    rules: CcnlTravelAllowance, event: TravelAllowanceEvent
) -> None:
    """Every table of the trasferta reports the ruleset, feature and date."""
    with pytest.raises(MissingRuleError) as raised:
        fixed_amount(event, rules, _RULESET)

    error = raised.value
    assert (error.ruleset, error.feature, error.as_of) == (
        _RULESET,
        "travel_allowance",
        _DAY,
    )


def test_a_missing_fact_of_the_diaria_says_which_and_when() -> None:
    """The overnight discount needs the overnight stay of that day."""
    share = TravelDailyShare(
        rate=Decimal(2), base="pay", no_overnight_discount=Decimal("0.5")
    )

    with pytest.raises(MissingRuleError) as raised:
        share_amount(_event(), share, Decimal(2600))

    error = raised.value
    assert error.as_of == _DAY
    assert error.feature == "travel_allowance"
    assert error.remediation == "Pass TravelAllowanceEvent.overnight."
    assert "depends on whether the day has an overnight stay away, and" in str(error)


@pytest.mark.parametrize(
    "event",
    [
        pytest.param(_event(), id="neither-stated"),
        pytest.param(_event(meals=0), id="overnight-unstated"),
        pytest.param(_event(overnight=False), id="meals-unstated"),
    ],
)
def test_quotas_without_meals_and_lodging_are_missing_facts(
    event: TravelAllowanceEvent,
) -> None:
    """A CCNL that pays by meals and lodging cannot price an unstated day."""
    with pytest.raises(MissingRuleError) as raised:
        quota_amount(event, _quotas(), _RULESET)

    assert raised.value.detail == (
        "the CCNL pays the trasferta by meals and lodging: state them"
    )

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "travel_allowance")


def test_quotas_apply_when_board_is_not_in_kind() -> None:
    """A meal and lodging paid in money use the ordinary quotas, not the band."""
    event = _event(board_in_kind=False, meals=1, overnight=True)

    assert quota_amount(event, _in_kind_quotas(), _RULESET) == Decimal("52.00")


def test_abroad_without_quotas_abroad_is_not_priced() -> None:
    """No quotas abroad: the caller states the daily amount."""
    event = _event(abroad=True, meals=1, overnight=False)

    with pytest.raises(MissingRuleError) as raised:
        quota_amount(event, _quotas(), _RULESET)

    assert raised.value.detail == (
        "the CCNL sets no quotas for a trasferta abroad: state daily_amount"
    )

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "travel_allowance")


def test_fixed_amount_pays_the_share_of_documented_overnight_expenses() -> None:
    """Twenty percent of 60 euros of documented expenses gives 12 euros."""
    rules = CcnlTravelAllowance(expense_share=Decimal("0.20"))
    event = _event(overnight=True, documented_expenses=Decimal(60))

    assert fixed_amount(event, rules, _RULESET) == Decimal("12.00")


def test_abroad_without_a_band_abroad_is_not_priced() -> None:
    """A band with an amount in Italy only has none abroad."""
    band = TravelAllowanceBand(hours_from=Decimal(0), italy=_series("10"))

    with pytest.raises(MissingRuleError) as raised:
        band_series(band, _event(abroad=True))

    assert raised.value.detail == (
        "the CCNL sets no amount for a trasferta abroad: state daily_amount"
    )

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "travel_allowance")


_BAND = TravelAllowanceBand(hours_from=Decimal(0), italy=_series("10"))
_SEVERAL_DAYS = CcnlTravelAllowance(bands=(_BAND,), mission_days_from=2)
_BY_DISTANCE = CcnlTravelAllowance(bands=(_BAND,), bands_by_distance=True)
_WITH_OVERNIGHT = CcnlTravelAllowance(bands=(_BAND,), overnight=_series("30"))


@pytest.mark.parametrize(
    ("rule", "event", "field", "what"),
    [
        pytest.param(
            partial(quota_amount, quotas=_quotas(above_hours=Decimal(6)), ruleset="x"),
            _event(),
            "hours_away",
            "the hours of service away",
            id="threshold",
        ),
        pytest.param(
            partial(quota_amount, quotas=_in_kind_quotas(), ruleset="x"),
            _event(),
            "board_in_kind",
            "whether board and lodging are in kind",
            id="in-kind",
        ),
        pytest.param(
            partial(quota_amount, quotas=_in_kind_quotas(), ruleset="x"),
            _event(board_in_kind=True),
            "hours_away",
            "the hours away of each day",
            id="in-kind-hours",
        ),
        pytest.param(
            partial(
                share_amount,
                share=TravelDailyShare(
                    rate=Decimal("0.2"),
                    base="pay",
                    no_overnight_deduction=Decimal(100),
                ),
                monthly=Decimal(2600),
            ),
            _event(),
            "overnight",
            "whether the day has an overnight stay away",
            id="lodging-deduction",
        ),
        pytest.param(
            partial(
                share_amount,
                share=TravelDailyShare(
                    rate=Decimal("0.2"),
                    base="pay",
                    partial_from_hours=Decimal(12),
                    partial_rate=Decimal("0.1"),
                ),
                monthly=Decimal(2600),
            ),
            _event(),
            "hours_away",
            "the hours away of each day",
            id="partial-day",
        ),
        pytest.param(
            partial(short_mission, rules=_SEVERAL_DAYS),
            _event(),
            "mission_days",
            "the calendar days of the whole mission",
            id="mission-days",
        ),
        pytest.param(
            partial(band_hours, rules=_BY_DISTANCE),
            _event(),
            "distance_km",
            "the kilometres of the trip",
            id="distance",
        ),
        pytest.param(
            partial(
                overnight_amount,
                rules=_WITH_OVERNIGHT,
                ruleset="x",
            ),
            _event(),
            "overnight",
            "whether the day has an overnight stay away",
            id="overnight-amount",
        ),
    ],
)
def test_a_missing_fact_of_the_day_names_what_to_supply(
    rule: Callable[[TravelAllowanceEvent], object],
    event: TravelAllowanceEvent,
    field: str,
    what: str,
) -> None:
    """Each rule names the fact of the day it reads and the field to pass."""
    with pytest.raises(MissingRuleError) as raised:
        rule(event)

    assert raised.value.detail == (
        f"the CCNL diaria depends on {what}, and the event does not state it"
    )


@pytest.mark.parametrize(
    ("rules", "event", "fact", "field"),
    [
        (
            CcnlTravelAllowance(quotas=_in_kind_quotas()),
            _event(),
            "whether board and lodging are in kind",
            "board_in_kind",
        ),
        (
            CcnlTravelAllowance(quotas=_in_kind_quotas()),
            _event(board_in_kind=True),
            "the hours away of each day",
            "hours_away",
        ),
        (
            CcnlTravelAllowance(overnight=_series("30"), quotas=_quotas()),
            _event(),
            "whether the day has an overnight stay away",
            "overnight",
        ),
    ],
)
def test_a_missing_fact_is_said_in_words_and_as_a_field(
    rules: CcnlTravelAllowance,
    event: TravelAllowanceEvent,
    fact: str,
    field: str,
) -> None:
    """The caller reads what the diaria depends on and the field to pass."""
    with pytest.raises(MissingRuleError) as raised:
        fixed_amount(event, rules, _RULESET)

    assert f"depends on {fact}, and the event" in str(raised.value)
    assert raised.value.remediation == f"Pass TravelAllowanceEvent.{field}."
