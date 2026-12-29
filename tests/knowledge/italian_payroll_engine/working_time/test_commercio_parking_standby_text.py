"""Commercio, sosta e parcheggi: protocol 3, arts. 1 and 2 (2026 text, PDF p. 520).

Art. 2: "euro 7.75 per ogni giornata feriale di reperibilità; euro 10.33
per ogni giornata festiva, o di riposo legale"; the interventions are paid
as overtime.  It is the only reperibilità of the CCNL: an employer stating
no sub-sector has none.  The article pays by the day: a week is the sum of
its days, an hour of standby has no rate.  Art. 1 places the parking
profiles on levels 1 to 6.  Art. 3 (PDF p. 520): ordinary Sunday work
takes "la sola maggiorazione del 20%", as at the betting agencies.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import StandbyEvent, StandbyKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_DAY = date(2026, 3, 10)


def _standby(subsector: str | None, level: str, *events: StandbyEvent) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="commercio-confcommercio",
            level_code=level,
            opening_state=PeriodState.zero(),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "standby_earning"),
        Decimal(0),
    )


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "kind", "quantity", "calls", "amount"),
    [
        ("5", StandbyKind.WORKED_DAY, "3", 0, "23.25"),
        ("4", StandbyKind.REST_DAY, "1", 2, "10.33"),
        ("6", StandbyKind.HOLIDAY, "2", 0, "20.66"),
        ("3", StandbyKind.WEEK, "1", 0, "46.50"),
        ("1", StandbyKind.WEEK_HOLIDAY_REST_DAY, "1", 0, "51.66"),
    ],
)
def test_the_standby_of_art_2(
    level: str, kind: StandbyKind, quantity: str, calls: int, amount: str
) -> None:
    """Per day 7.75 or 10.33, no fee for a call."""
    event = StandbyEvent(_DAY, kind, Decimal(quantity), calls=calls)

    assert _standby("sosta_parcheggi", level, event) == Decimal(amount)


def test_an_hour_of_standby_has_no_rate() -> None:
    """The article pays by the day only."""
    event = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(8))

    with pytest.raises(MissingRuleError, match="by the day only"):
        _standby("sosta_parcheggi", "5", event)


def test_the_other_employers_have_no_standby() -> None:
    """No sub-sector: the CCNL has no reperibilità."""
    event = StandbyEvent(_DAY, StandbyKind.WORKED_DAY, Decimal(1))

    with pytest.raises(MissingRuleError):
        _standby(None, "5", event)


@pytest.mark.census("commercio-confcommercio")
def test_the_parking_profiles_are_on_the_levels_of_the_ccnl() -> None:
    """Art. 1: levels 1 to 6 of the general classification, no level of its own."""
    codes = [level.code for level in load_ccnl("commercio-confcommercio").levels]

    assert {"1", "2", "3", "4", "5", "6"} <= set(codes)
    assert not any("sosta" in code.lower() for code in codes)


@pytest.mark.census("commercio-confcommercio")
def test_the_ordinary_sunday_work_of_art_3() -> None:
    """20% in place of the 30% of art. 156."""
    ccnl, _ = with_subsector(
        load_ccnl("commercio-confcommercio"), "sosta_parcheggi", None, level_code="5"
    )
    work = ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None

    assert {
        band.code: band.rate.value_at(_DAY)
        for band in work.time_supplements.supplement_bands
        if band.work.value == "sunday"
    } == {"TDS_DOMENICA_20": Decimal("0.20")}
