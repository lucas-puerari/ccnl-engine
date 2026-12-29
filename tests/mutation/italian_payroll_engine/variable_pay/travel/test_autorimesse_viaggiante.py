"""Hand oracle: the Autorimesse trasferta, of the personale viaggiante only.

CCNL ANIASA 2025-2027, art. 22 (PDF pp. 48-49): the personale viaggiante
gets "per il pernottamento: € 55,00 per ogni pasto: € 30,00" in Italy and
"€ 75,00" and "€ 35,00" abroad; with board and lodging "convenzionato alla
pari con il trattamento di vitto e alloggio dei viaggiatori", in place of
those, 5.50 / 6.50 / 8.50 in Italy and 7.00 / 8.50 / 11.00 abroad for 8-12,
12-18 and 18-24 hours away; nothing for a service of up to 6 hours.  The
altro personale is refunded its costs: no allowance.  March 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.quota.models import TravelQuotas

_DAY = date(2026, 3, 10)
_DRIVER = frozenset({"personale_viaggiante"})


def _daily(roles: frozenset[str] | None = _DRIVER, **changes: object) -> Decimal:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 1,
        "outside_municipality": True,
        "meals_lodging": "none",
        "tfr_base": "none",
        "hours_away": Decimal(20),
        "meals": 2,
        "overnight": True,
        "board_in_kind": False,
        **changes,
    }
    event = TravelAllowanceEvent(**fields)  # type: ignore[arg-type]
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="autorimesse-ic35",
        level_code="B1",
        opening_state=PeriodState.zero(),
        events=(event,),
        roles=roles,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "115.00"),
        ({"meals": 1, "overnight": False}, "30.00"),
        ({"meals": 0, "overnight": True}, "55.00"),
        ({"abroad": True}, "145.00"),
        ({"abroad": True, "meals": 1, "overnight": False}, "35.00"),
        ({"hours_away": Decimal(6)}, "0"),
        ({"hours_away": Decimal("6.5"), "meals": 1, "overnight": False}, "30.00"),
    ],
    ids=["italy-whole", "one-meal", "night", "abroad", "abroad-meal", "6h", "6.5h"],
)
def test_the_quotas_of_the_driver(changes: dict[str, object], daily: str) -> None:
    """Two meals and the night: 2 x 30 + 55 in Italy, 2 x 35 + 75 abroad."""
    assert _daily(_DRIVER, **changes) == Decimal(daily)


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(
    ("hours", "abroad", "daily"),
    [
        ("7.5", False, "0"),
        ("8", False, "5.50"),
        ("12", False, "6.50"),
        ("18", False, "8.50"),
        ("24", False, "8.50"),
        ("8", True, "7.00"),
        ("12", True, "8.50"),
        ("24", True, "11.00"),
    ],
)
def test_board_in_kind_pays_by_the_hours_away(
    hours: str, abroad: bool, daily: str
) -> None:
    """Board and lodging agreed in kind: the bands of hours replace the quotas."""
    got = _daily(hours_away=Decimal(hours), abroad=abroad, board_in_kind=True)
    assert got == Decimal(daily)


def test_the_other_staff_are_refunded_only() -> None:
    """The altro personale is refunded its costs: no allowance."""
    assert _daily(frozenset()) == Decimal(0)


@pytest.mark.parametrize(
    ("roles", "changes", "match"),
    [
        (None, {}, "some roles only"),
        (_DRIVER, {"board_in_kind": None}, "in kind"),
        (_DRIVER, {"hours_away": None}, "hours of service"),
        (_DRIVER, {"meals": None}, "meals and lodging"),
    ],
    ids=["roles", "in-kind", "hours", "meals"],
)
def test_a_fact_the_allowance_needs_is_stated(
    roles: frozenset[str] | None, changes: dict[str, object], match: str
) -> None:
    """The roles, whether board is in kind, the hours and the meals."""
    with pytest.raises(MissingRuleError, match=match):
        _daily(roles, **changes)


def test_the_quotas_abroad_come_in_pairs() -> None:
    """A meal abroad without the overnight stay abroad is not a rule."""
    series = TimeSeries.model_validate({
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "35"}]
    })
    with pytest.raises(ValidationError, match="both the meal and the overnight"):
        TravelQuotas(meal=series, overnight=series, abroad_meal=series)
