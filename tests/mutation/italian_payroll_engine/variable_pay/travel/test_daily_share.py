"""A diaria that is a share of the daily pay: Commercio art. 179.

"una diaria non inferiore al doppio della quota giornaliera della
retribuzione di fatto di cui all'art. 208; qualora non vi sia pernottamento
fuori sede la diaria verrà ridotta di un terzo".  Level 4 in March 2026:
(1257.46 + 524.22) x 2 / 26 = 137.05 a day; 91.37 without the night away.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.rules import share_amount
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

_DAY = date(2026, 3, 10)


def _trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 2,
        "outside_municipality": True,
        "meals_lodging": "none",
        "overnight": True,
        "tfr_base": "none",
        **changes,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _daily(event: TravelAllowanceEvent) -> Decimal:
    result = _run(event, ccnl=("commercio-confcommercio", "4"))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "137.05"),
        ({"overnight": False}, "91.37"),
        ({"habitual_travel": True}, "123.35"),
        ({"mission_over_month": True, "overnight": False}, "82.23"),
    ],
    ids=["night-away", "no-night", "habitual", "long-no-night"],
)
def test_twice_the_daily_pay_less_its_discounts(
    changes: dict[str, object], daily: str
) -> None:
    """A third less without the night away; 10% less for habitual or long travel."""
    assert _daily(_trip(**changes)) == Decimal(daily)


def test_the_night_away_is_a_fact_the_event_states() -> None:
    """The CCNL lowers the diaria without it: unstated, the run stops."""
    with pytest.raises(MissingRuleError, match="overnight stay"):
        _daily(_trip(overnight=None))


def test_a_share_without_discounts_reads_no_fact() -> None:
    """20% of a 1300 minimum over 26 is 10.00, whatever the night."""
    share = TravelDailyShare(rate=Decimal("0.20"), base="minimum")
    assert share_amount(_trip(overnight=None), share, Decimal(1300)) == Decimal(10)


def test_the_hiring_letter_exempts_only_where_the_ccnl_says_so() -> None:
    """Agreed at hiring: nothing; unstated: the run stops."""
    share = TravelDailyShare(
        rate=Decimal("0.20"), base="minimum", hiring_letter_exempts=True
    )
    assert share_amount(_trip(agreed_at_hiring=True), share, Decimal(1300)) == 0
    with pytest.raises(MissingRuleError, match="hiring letter"):
        share_amount(_trip(), share, Decimal(1300))


def test_the_share_is_bounded() -> None:
    """A share above five days of pay or a discount over the whole is rejected."""
    with pytest.raises(ValidationError):
        TravelDailyShare(rate=Decimal(6), base="pay")
    with pytest.raises(ValidationError):
        TravelDailyShare(
            rate=Decimal(1), base="pay", no_overnight_discount=Decimal("1.01")
        )
    whole = TravelDailyShare(
        rate=Decimal(1), base="pay", no_overnight_discount=Decimal(1)
    )
    assert whole.no_overnight_discount == 1


@pytest.mark.parametrize(
    ("abroad", "overrides", "hours", "expected"),
    [
        (True, True, 7, 20),
        (True, True, 24, 20),
        (True, True, 6, 0),
        (True, False, 7, 10),
        (False, True, 7, 10),
    ],
)
def test_foreign_override_preserves_the_duration_threshold(
    abroad: bool, overrides: bool, hours: int, expected: int
) -> None:
    """The option displaces both preferential inputs only on eligible foreign days."""
    share = TravelDailyShare(
        rate=Decimal("0.15"),
        base="pay",
        abroad_rate=Decimal("0.20"),
        abroad_rate_overrides=overrides,
        habitual_rate=Decimal("0.10"),
        partial_from_hours=Decimal(6),
        partial_rate=Decimal("0.10"),
    )
    trip = _trip(abroad=abroad, habitual_travel=True, hours_away=Decimal(hours))
    assert share_amount(trip, share, Decimal(2600)) == Decimal(expected)


_FIAVET = TravelDailyShare(
    rate=Decimal("0.15"),
    base="pay",
    abroad_rate=Decimal("0.20"),
    partial_from_hours=Decimal(6),
    partial_rate=Decimal("0.10"),
)


@pytest.mark.parametrize(
    ("hours", "abroad", "daily"),
    [
        (Decimal(24), False, Decimal("15.00")),
        (Decimal(24), True, Decimal("20.00")),
        (Decimal(10), False, Decimal("10.00")),
        (Decimal(10), True, Decimal("10.00")),
        (Decimal(6), False, Decimal(0)),
    ],
)
def test_the_agenzie_di_viaggio_diaria_by_the_hours_away(
    hours: Decimal, abroad: bool, daily: Decimal
) -> None:
    """Agenzie di viaggio art. 184 c. 2 d and c. 6, 2,600 a month: 100 a day.

    15% a whole day, 20% abroad; under 24 hours but over 6, 10%; 6 or fewer
    hours, nothing.
    """
    trip = _trip(hours_away=hours, abroad=abroad)
    assert share_amount(trip, _FIAVET, Decimal(2600)) == daily


def test_a_partial_day_needs_the_hours_away() -> None:
    """Without the hours the share of the day is not known."""
    with pytest.raises(MissingRuleError, match="hours away"):
        share_amount(_trip(), _FIAVET, Decimal(2600))


def test_a_partial_day_needs_its_rate() -> None:
    """The hours of a partial day without its rate are rejected."""
    with pytest.raises(ValidationError, match="partial day"):
        TravelDailyShare(
            rate=Decimal("0.15"), base="pay", partial_from_hours=Decimal(6)
        )
