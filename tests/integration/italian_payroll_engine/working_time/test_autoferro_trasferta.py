"""Hand oracle: the trasferta of the Autoferrotranvieri, March 2026.

Parametro 140: retribuzione normale 1,597.65 less the rises since the freeze
of 2015, 250 x 140 / 175 = 200.00: quota giornaliera 1,397.65 / 30.  The EDR
2024 (32.00) "non rientra nella retribuzione normale" (intesa 11 dicembre 2024,
p. 2) and stays out.  Art. 20 (ASSTRA): diaria parziale 15% past 7
hours away (rail 4, navigation 5), intera 50% past 12 (rail 7, navigation 8),
pernottazione 40% with a night away.  Art. 20/B (ANAV): 13.27, 26.55, 39.82
past 7, 14, 21 hours; the impiegati 39.82 a day past 21 hours of mission.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAILY = Decimal("1397.65") / Decimal(30)


def _event(
    hours: str | None = None,
    *,
    overnight: bool | None = False,
    mission: str | None = None,
    daily: str | None = None,
) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=None if hours is None else Decimal(hours),
        overnight=overnight,
        mission_hours=None if mission is None else Decimal(mission),
        daily_amount=None if daily is None else Decimal(daily),
    )


def _run(
    event: TravelAllowanceEvent,
    subsector: str | None = None,
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(80), subsector=subsector),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="autoferrotranvieri-internavigatori",
            level_code="140",
            category=category,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _amount(result: PeriodResult) -> Decimal:
    (item,) = [i for i in result.pay_items if type(i).__name__ == "TravelAllowanceItem"]
    return item.amount


def _notices(result: PeriodResult) -> list[bool]:
    return [n.blocks for n in result.notices if n.code == "travel_subsector_default"]


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize(
    ("subsector", "hours", "overnight", "share"),
    [
        (None, "13", True, "0.90"),
        (None, "13", False, "0.50"),
        (None, "10", True, "0.55"),
        (None, "10", False, "0.15"),
        (None, "12", False, "0.15"),
        ("ferrovie", "8", False, "0.50"),
        ("ferrovie", "5", False, "0.15"),
        ("navigazione", "6", False, "0.15"),
        ("navigazione", "9", True, "0.90"),
    ],
)
def test_asstra_shares_of_the_daily_pay(
    subsector: str | None, hours: str, overnight: bool, share: str
) -> None:
    """Diaria parziale or intera, with the pernottazione on a night away."""
    result = _run(_event(hours, overnight=overnight), subsector)

    assert _amount(result) == money(Decimal(share) * _DAILY)


def test_a_short_absence_pays_nothing_without_asking_the_night() -> None:
    """Seven hours of a road service are not a trasferta."""
    assert _amount(_run(_event("7", overnight=None))) == Decimal(0)


def test_the_night_away_must_be_stated() -> None:
    """The pernottazione depends on whether the day has a night away."""
    with pytest.raises(MissingRuleError, match="overnight"):
        _run(_event("13", overnight=None))


def test_no_subsector_is_priced_with_a_notice_that_does_not_block() -> None:
    """The ASSTRA road rule, with a non-blocking notice; none once stated."""
    assert _notices(_run(_event("13"))) == [False]
    assert _notices(_run(_event("13"), "ferrovie")) == []
    assert _notices(_run(_event(daily="10.00"))) == []


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize(
    ("hours", "amount"),
    [("5", "0"), ("10", "13.27"), ("15", "26.55"), ("22", "39.82")],
)
def test_anav_fractions_of_the_travelling_staff(hours: str, amount: str) -> None:
    """One, two or three thirds of 39.82 by the hours away."""
    assert _amount(_run(_event(hours), "anav")) == Decimal(amount)


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize(("mission", "amount"), [("20", "0"), ("30", "39.82")])
def test_anav_impiegati_past_21_hours_of_mission(mission: str, amount: str) -> None:
    """39.82 a day once the mission passes 21 hours, nothing below."""
    event = _event(mission=mission)
    result = _run(event, "anav", WorkerCategory.IMPIEGATO)

    assert _amount(result) == Decimal(amount)
