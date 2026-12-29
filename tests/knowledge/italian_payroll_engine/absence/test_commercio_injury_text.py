"""Commercio Confcommercio art. 193, injury in the 2026 text (PDF p. 211).

The employer tops the INAIL indemnity up to 60% of the net daily pay for
the three days of carenza, 90% for days 5 to 20 and 100% from day 21; for
apprentices points 2) and 3) are 80% and 90%.  The bands run from the day
after the injury: offsets 4 and 20.  "Per il periodo successivo al 180°
giorno resta esclusa la maturazione della retribuzione": the top-up ends
after the 180th day, the injury day the first, a band from offset 180 at 0.

Injured on 1 January 2026, the 180th day is 29 June: the June top-up of an
inability running to 31 August is the one of an inability ending on 29
June, as 30 June adds no top-up and its INAIL indemnity takes nothing from
the days before.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_WORK = load_ccnl("commercio-confcommercio").work_rules
_ABSENCE = None if _WORK is None else _WORK.insured_absence
_INJURY = None if _ABSENCE is None else _ABSENCE.injury


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("apprentice", "expected"),
    [
        (False, [(4, Decimal("0.90")), (20, Decimal(1)), (180, Decimal(0))]),
        (True, [(4, Decimal("0.80")), (20, Decimal("0.90")), (180, Decimal(0))]),
    ],
)
def test_the_measures_of_art_193(
    *, apprentice: bool, expected: list[tuple[int, Decimal]]
) -> None:
    """60% carenza, then 90% and 100%, or 80% and 90% for an apprentice."""
    assert _INJURY is not None
    rules = _INJURY.for_worker(apprentice=apprentice)

    assert rules.carenza_rate == Decimal("0.60")
    assert [(b.day_from, b.rate) for b in rules.integration_bands] == expected
    assert rules.net_basis is True


def _june_top_up(ended_on: date) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            events=(WorkInjuryEvent(date(2026, 1, 1), ended_on),),
            employment_period=EmploymentPeriod(date(2020, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (top_up,) = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    return top_up


@pytest.mark.census("commercio-confcommercio")
def test_no_top_up_after_the_180th_day() -> None:
    """30 June, the 181st day, neither adds a top-up nor takes one away."""
    assert _june_top_up(date(2026, 8, 31)) == _june_top_up(date(2026, 6, 29))
