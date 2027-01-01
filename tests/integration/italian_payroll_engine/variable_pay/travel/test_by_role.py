"""The trasferta of a role in place of the CCNL one (``by_role``).

Commercio art. 185 (2026 text, PDF p. 204) pays the goods drivers a share of
the daily quota by the hours away, in place of the diaria of art. 183.
March 2026, level 4: 1781.68 / 26 x 0.80 = 54.82 for 14 hours away; the
diaria of art. 183 is 1781.68 x 2 / 26 = 137.05.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(
    roles: frozenset[str] | None, *, daily_amount: Decimal | None = None
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=roles,
            events=(_trip(hours_away=Decimal(14), daily_amount=daily_amount),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _daily(result: PeriodResult) -> Decimal:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


def _notices(result: PeriodResult) -> list[str]:
    return [i.message for i in result.issues if i.code == "travel_role_default"]


@pytest.mark.parametrize(
    ("roles", "daily"),
    [
        ({"trasporto_merci"}, "54.82"),
        ({"trasporto_merci", "impianto_carburante_autostradale"}, "54.82"),
        ({"impianto_carburante_autostradale"}, "137.05"),
        (set(), "137.05"),
    ],
    ids=["role", "role-and-another", "another-role", "none"],
)
def test_the_role_of_the_worker_picks_the_allowance(
    roles: set[str], daily: str
) -> None:
    """A role of ``by_role`` takes its allowance; any other the CCNL one."""
    result = _run(frozenset(roles))

    assert _daily(result) == Decimal(daily)
    assert _notices(result) == []


def test_unknown_roles_take_the_ccnl_allowance_with_a_notice() -> None:
    """Roles not stated: the CCNL diaria and one provisional notice."""
    result = _run(None)
    (message,) = _notices(result)
    (issue,) = (i for i in result.issues if i.code == "travel_role_default")

    assert _daily(result) == Decimal("137.05")
    assert "(trasporto_merci, trasporto_mobili)" in message
    assert issue.status.value == "provisional"
    assert issue.fact == "roles"
    assert issue.capability == "travel_allowance"
    assert not issue.blocks


def test_a_stated_amount_needs_no_roles() -> None:
    """An event with its own amount is not priced from the CCNL: no notice."""
    assert _notices(_run(None, daily_amount=Decimal(50))) == []


def test_two_roles_with_their_own_allowance_are_rejected() -> None:
    """The worker holds both: the trip's role must be stated."""
    with pytest.raises(
        InvalidInputError, match=r"\(trasporto_merci, trasporto_mobili\)"
    ) as caught:
        _run(frozenset({"trasporto_merci", "trasporto_mobili"}))

    assert caught.value.field == "Employment.roles"
