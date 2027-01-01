"""Federmeccanica art. 7: 8% more past the yearly 'quote esenti'.

"Per le ore di straordinario in regime di «quote esenti» dall'accordo
preventivo eccedenti le 40 ore annue, per i lavoratori turnisti e per i
lavoratori non turnisti che lavorino in aziende con oltre 200 dipendenti,
ovvero le 48 ore annue, per i lavoratori non turnisti che lavorino in
aziende fino a 200 dipendenti, sarà corrisposta una maggiorazione
aggiuntiva pari all'8%" (ipotesi of 22 November 2025, p. 35).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_SLUG = "metalmeccanico-federmeccanica"
_DAY = date(2026, 3, 10)


def _run(event: OvertimeEvent, headcount: int) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(headcount)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_SLUG,
            level_code="D1",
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
    return any(i.code == "overtime_exempt_quota_unknown" for i in result.issues)


def test_the_run_pays_the_premium_past_the_quota() -> None:
    """D1, 10 hours at 10.0696: 2 x 1.25 + 8 x 1.30 = 129.90.

    Six past the 48 add 4.83, ten past the 40 add 8.05.
    """
    plain = _run(OvertimeEvent(_DAY, hours=Decimal(10)), 50)
    small = _run(
        OvertimeEvent(
            _DAY,
            hours=Decimal(10),
            exempt_quota_hours_before=Decimal(44),
            in_periodic_shift=False,
        ),
        50,
    )
    large = _run(
        OvertimeEvent(_DAY, hours=Decimal(10), exempt_quota_hours_before=Decimal(44)),
        300,
    )
    assert (_pay(plain), _pay(small), _pay(large)) == (
        Decimal("129.90"),
        Decimal("134.73"),
        Decimal("137.95"),
    )
    assert not _limited(plain)
    assert not _limited(small)
    assert not _limited(large)
    unknown = _run(
        OvertimeEvent(_DAY, hours=Decimal(10), exempt_quota_hours_before=Decimal(44)),
        50,
    )
    assert _pay(unknown) == Decimal("129.90")
    (issue,) = (i for i in unknown.issues if i.code == "overtime_exempt_quota_unknown")
    assert issue.fact == "in_periodic_shift"
    (decision,) = (
        d for d in small.decisions if d.reason_code == "overtime_exempt_quota_premium"
    )
    assert decision.inputs["hours_past_quota"] == Decimal(6)


def test_a_caller_multiplier_is_applied_as_given() -> None:
    """An explicit multiplier prevails: no premium, no limitation."""
    event = OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        multiplier=Decimal("1.5"),
        exempt_quota_hours_before=Decimal(60),
    )
    result = _run(event, 300)
    assert not any(
        d.reason_code == "overtime_exempt_quota_premium" for d in result.decisions
    )
    assert not _limited(result)
