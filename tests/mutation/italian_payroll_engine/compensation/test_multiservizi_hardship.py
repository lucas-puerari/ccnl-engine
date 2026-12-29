"""Hand oracle: the Multiservizi hardship allowance, 15% of the daily tabellare.

Art. 24 and art. 19, July 2025, level 2 tabellare 779.21: five days a week
15% x 779.21 / 22 = 5.3128, 5.31 a day; six days 15% x 779.21 / 26 =
4.4954, 4.50 a day.  Three qualifying days: 15.93 and 13.50.
"""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.compensation.presence.rules import add_daily_presence
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("multiservizi-anip")
_DAY = date(2025, 7, 1)
_TABELLARE = Decimal("779.21")
_ROLE = frozenset({"lavoro_disagiato"})
_EMPTY = MonthlyPayChain(base=_TABELLARE, seniority=Decimal(0), allowances=())


def _paid(
    roles: frozenset[str], days: int | None, week_days: int | None
) -> dict[str, Decimal]:
    chain = add_daily_presence(
        _EMPTY,
        _CCNL.parameters.daily_presence_allowances,
        _DAY,
        roles,
        days,
        None,
        tabellare=_TABELLARE,
        week_days=week_days,
    )
    return {a.code: amount for a, amount in chain.allowances}


@pytest.mark.parametrize(
    ("week_days", "days", "amount"),
    [
        (5, 3, "15.93"),
        (None, 3, "15.93"),
        (6, 3, "13.50"),
        (5, 1, "5.31"),
        (5, 0, "0.00"),
    ],
)
def test_hardship_days(week_days: int | None, days: int, amount: str) -> None:
    """The day rounded to the cent, times the qualifying days."""
    assert _paid(_ROLE, days, week_days) == {"HARDSHIP": Decimal(amount)}


def test_no_role_or_no_count_pays_nothing() -> None:
    """Without the role, or without the count, nothing is added."""
    assert _paid(frozenset(), 3, 5) == {}
    assert _paid(_ROLE, None, 5) == {}


def _rule(**fields: object) -> dict[str, object]:
    return {
        "code": "X",
        "description": "x",
        "rate": {
            "periods": [{"valid_from": _DAY, "valid_until": None, "value": "0.15"}]
        },
        **fields,
    }


def test_a_fixed_rate_is_paid_as_it_stands() -> None:
    """Without divisors the rate is the amount of a day."""
    rule = DailyPresenceAllowance.model_validate(_rule())
    assert rule.daily_amount(_DAY, _TABELLARE, 5) == Decimal("0.15")


@pytest.mark.parametrize(
    ("fields", "message"),
    [
        ({"tabellare_divisors": {5: 22}, "ferie_from": _DAY}, "has no ferie"),
        ({"tabellare_divisors": {7: 22}}, "divisors of 5 or 6"),
        ({"tabellare_divisors": {5: 0}}, "divisors of 5 or 6"),
    ],
)
def test_divisors_are_checked(fields: dict[str, object], message: str) -> None:
    """A share of the tabellare has no ferie and a divisor of 5 or 6 days."""
    with pytest.raises(ValidationError, match=message):
        DailyPresenceAllowance.model_validate(_rule(**fields))


def test_divisors_of_5_and_6_at_their_bounds_load() -> None:
    """Divisor 1 on 6 days is accepted."""
    rule = DailyPresenceAllowance.model_validate(_rule(tabellare_divisors={6: 1}))
    assert rule.daily_amount(_DAY, Decimal(100), None) == Decimal("15.00")


@pytest.mark.census("multiservizi-anip")
@pytest.mark.census("multiservizi-cooperative-confapi")
@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [
        ("multiservizi-anip", "15.93"),
        ("multiservizi-cooperative-confapi", "16.77"),
    ],
    ids=["anip", "cooperative"],
)
def test_a_run_pays_the_hardship_days(ccnl_id: str, amount: str) -> None:
    """March 2026, level 2, three days: 779.21 still, or 819.21, 5.59 a day."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code="2",
            opening_state=PeriodState.zero(),
            roles=_ROLE,
            presence_days=3,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    items = {getattr(i, "allowance_code", None): i.amount for i in result.pay_items}
    assert items["HARDSHIP"] == Decimal(amount)
