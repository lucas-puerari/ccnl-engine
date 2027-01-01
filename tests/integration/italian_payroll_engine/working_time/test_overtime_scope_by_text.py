"""Overtime by sub-sector and by population, read on the signed texts.

- Tessile-moda artigianato art. 43 (PDF pp. 77-78): the Settore Chimica,
  Gomma-Plastica, Vetro pays 25% day, 65% night, 60% holiday or Sunday and
  70% night holiday and Sunday night overtime; the Settore Ceramica 24%
  day, 45% night and 45% holiday overtime, no night holiday row (45%, the
  higher absorbs the lower). Both pay one day rate past 40 hours; a run
  stating no sub-sector keeps the Tessile/Moda rates.
- Dirigenza funzioni centrali art. 71 c. 1: overtime only for the dirigenti
  sanitari of art. 56; the stored prima and seconda fascia are owed none.
- Orafi argentieri art. 6: no night holiday overtime row; the caller states
  the multiplier, and the coverage note says so.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_DAY = date(2026, 3, 10)
_TESSILE = "tessile-moda-artigianato-confartigianato"


def test_tessile_chimica_night_overtime_in_a_run() -> None:
    """Level 3 chimica, 10 night overtime hours: 65%, the 30% not added on top."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10), subsector="chimica"),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_TESSILE,
            level_code="3",
            opening_state=PeriodState.zero(),
            events=(
                OvertimeEvent(_DAY, Decimal(10), Decimal(20), kind=OvertimeKind.NIGHT),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert decision.inputs["multiplier"] == Decimal("1.65")
    assert decision.inputs["band_code"] == "OT_NOTTURNO_CHIMICA_VETRO"
    (amount,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))
    assert amount == Decimal("330.00")
