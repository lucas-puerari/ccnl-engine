"""A diaria of a level, and a trasferta spent wholly ill."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import capped
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

_DAY = date(2026, 3, 10)


def _allowance(divisor: int, **fields: object) -> CcnlTravelAllowance:
    share = TravelDailyShare(rate=Decimal("0.5"), base="pay", divisor=Decimal(divisor))
    return CcnlTravelAllowance.model_validate({
        "daily_share": share,
        "tfr_base": "none",
        **fields,
    })


@pytest.mark.parametrize(("level", "divisor"), [("Q", 26), ("3", 25), (None, 25)])
def test_a_level_with_its_own_diaria_takes_it(level: str | None, divisor: int) -> None:
    """Level Q over 26, every other level over the 25 of the CCNL."""
    rules = _allowance(25, by_level={"Q": _allowance(26)})
    terms = TravelTerms(rules=rules, ruleset="r", level_code=level)

    found = terms.resolved(_DAY)

    assert found is not None
    assert found.daily_share is not None
    assert found.daily_share.divisor == Decimal(divisor)


@pytest.mark.parametrize(
    ("limit", "before", "sick", "days", "daily"),
    [(10, 10, 3, 3, "0"), (1, 0, 2, 2, "40")],
    ids=["all-three-past", "one-of-two-past"],
)
def test_the_days_ill_past_the_limit_are_not_paid(
    limit: int, before: int, sick: int, days: int, daily: str
) -> None:
    """Three days of trasferta: none left pays nothing, else the days left."""
    terms = TravelTerms(rules=_allowance(25, sickness_days=limit), ruleset="r")
    event = TravelAllowanceEvent(
        _DAY, 3, True, "none", sick_days=sick, sick_days_before=before
    )

    paid, amount = capped(event, terms, Decimal(40))

    assert (paid.days, amount) == (days, Decimal(daily))
