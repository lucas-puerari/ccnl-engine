"""Part-time supplementary hours past a yearly share of the agreed hours.

Federmeccanica (CCNL 5 February 2021, p. 58): 10% up to 50% of the normal
annual part-time hours, 20% past it; Logistica Confetra art. 56 cc. 16-17:
18% up to 30% of the agreed hours, 40% past it.  With 1040 agreed hours
the shares end at 520 and 312 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)
_ANNUAL = Decimal(1040)
_SUPPLEMENTARY = OvertimeKind.SUPPLEMENTARY


def _event(before: Decimal | None, annual: Decimal | None = _ANNUAL) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        kind=_SUPPLEMENTARY,
        supplementary_hours_before=before,
        agreed_annual_hours=annual,
    )


def _run(slug: str, level: str, event: OvertimeEvent) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=slug,
            level_code=level,
            opening_state=PeriodState.zero(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _pay(result: PeriodResult) -> Decimal:
    (amount,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))
    return amount


def _limited(result: PeriodResult) -> bool:
    return any(i.code == "overtime_supplementary_share_unknown" for i in result.issues)


def test_logistica_pays_forty_percent_past_the_share() -> None:
    """Level 3, 10 hours: 136.74 at 18% (hourly 11.588); past 312 hours 162.24."""
    plain = _run("logistica-trasporto-confetra", "3", _event(None))
    past = _run("logistica-trasporto-confetra", "3", _event(Decimal(500)))
    assert (_pay(plain), _pay(past)) == (Decimal("136.74"), Decimal("162.24"))
    assert _limited(plain)
    assert not _limited(past)


def test_federmeccanica_splits_an_event_crossing_the_share() -> None:
    """D1 (hourly 10.0695), 10 hours at 10%: 110.76; 5 past 520 at 20%: 115.80."""
    within = _run("metalmeccanico-federmeccanica", "D1", _event(Decimal(500)))
    crossing = _run("metalmeccanico-federmeccanica", "D1", _event(Decimal(515)))
    assert (_pay(within), _pay(crossing)) == (Decimal("110.76"), Decimal("115.80"))
    (decision,) = (
        d
        for d in crossing.decisions
        if d.reason_code == "part_time_supplementary_excess"
    )
    assert decision.inputs["hours_past_threshold"] == Decimal(5)


def test_a_caller_multiplier_is_applied_as_given() -> None:
    """An explicit multiplier prevails: no split, no limitation."""
    event = OvertimeEvent(
        _DAY, hours=Decimal(10), kind=_SUPPLEMENTARY, multiplier=Decimal("1.3")
    )
    result = _run("logistica-trasporto-confetra", "3", event)
    assert not _limited(result)
    assert not any(
        d.reason_code == "part_time_supplementary_excess" for d in result.decisions
    )
