"""Commercio arts. 184 and 185 (2026 text, PDF p. 204): the forfait trasferte.

Art. 185 pays the "addetti al trasporto delle merci a mezzo autocarri e
autotreni, comandati a prestare servizio extraurbano", "in sostituzione
della diaria di cui al precedente art. 183", a share of "la quota
giornaliera della retribuzione di fatto di cui all'art. 212": "50% [...]
per le assenze da 9 a 11 ore", "80% [...] per le assenze superiori a 11 e
fino a 16 ore", "120% [...] per le assenze superiori a 16 e fino a 24 ore".
Art. 184 pays the staff "addetto al trasporto e messa in opera di mobili"
"70% della quota giornaliera".  March 2026, level 4: the monthly
retribuzione di fatto is 1257.46 + 524.22 = 1781.68, its daily quota
1781.68 / 26 = 68.5262: 34.26, 54.82, 82.23 and 47.97.  A worker of
neither role keeps the diaria of art. 183: 1781.68 x 2 / 26 = 137.05.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_SLUG = "commercio-confcommercio"


def _run(roles: frozenset[str] | None, **changes: object) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id=_SLUG,
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=roles,
            events=(_trip(**changes),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _daily(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hours", "daily"),
    [
        ("8", "0"),
        ("9", "34.26"),
        ("11", "34.26"),
        ("11.5", "54.82"),
        ("16", "54.82"),
        ("16.5", "82.23"),
        ("24", "82.23"),
    ],
    ids=["under-9", "9", "11", "past-11", "16", "past-16", "24"],
)
def test_the_goods_driver_is_paid_by_the_hours_away(hours: str, daily: str) -> None:
    """Art. 185: 50%, 80% and 120% of the daily quota by the hours away."""
    result = _run(frozenset({"trasporto_merci"}), hours_away=Decimal(hours))

    assert _daily(result) == Decimal(daily)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("overnight", [True, False], ids=["overnight", "day-trip"])
def test_the_furniture_fitter_is_paid_seventy_percent(overnight: bool) -> None:
    """Art. 184: 70% of the daily quota, with or without a night away."""
    result = _run(frozenset({"trasporto_mobili"}), overnight=overnight)

    assert _daily(result) == Decimal("47.97")


@pytest.mark.census("commercio-confcommercio")
def test_a_worker_of_neither_role_keeps_the_diaria_of_art_183() -> None:
    """No role of art. 184 or 185: twice the daily quota, no notice."""
    result = _run(frozenset())

    assert _daily(result) == Decimal("137.05")
    assert "travel_role_default" not in {i.code for i in result.issues}


@pytest.mark.census("commercio-confcommercio")
def test_unknown_roles_take_the_diaria_of_art_183_with_a_notice() -> None:
    """Roles not stated: the general diaria, and a notice naming the roles."""
    result = _run(None)
    (issue,) = (i for i in result.issues if i.code == "travel_role_default")

    assert _daily(result) == Decimal("137.05")
    assert "trasporto_merci" in issue.message
