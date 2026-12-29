"""Alimentari arts. 31 and 51, the hourly quota over 173, PDF pp. 85 and 117.

Art. 31: the premiums "debbono essere applicate sulla quota oraria di
retribuzione ottenuta dividendo per 173 la retribuzione mensile di fatto (e
cioè minimo tabellare, ex indennità di contingenza, eventuali scatti di
anzianità, eventuale superminimo, eventuale aumento individuale)".  Art. 51
lettera A b): the unpaid normal hours "saranno calcolate dividendo per 173
la retribuzione mensile e da questa detratte": the pay of the month, whose
E.D.R. (art. 51 A c, p. 116) the premiums do not count.  The I.A.R. ("incide
esclusivamente su tredicesima, quattordicesima e T.F.R.") stays out of both.
Level 3, March 2026, no step: (1566.16 + 522.32) / 173 = 12.0721 an hour of
overtime, with the 10.33 of the E.D.R. 12.1318 an hour not worked.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.inputs import OvertimeEvent


def _event_item(event: OvertimeEvent | AbsenceEvent) -> tuple[str, Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector="carni"),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="alimentari-federalimentare",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    return item.kind, item.amount


@pytest.mark.census("alimentari-federalimentare")
def test_overtime_takes_the_quota_over_173() -> None:
    """Two day overtime hours at 45%: 2 x 12.0721 x 1.45 = 35.01."""
    event = OvertimeEvent(
        date(2026, 3, 10), hours=Decimal(2), kind=OvertimeKind.WEEKDAY
    )

    assert _event_item(event)[1] == Decimal("35.01")


@pytest.mark.census("alimentari-federalimentare")
def test_unpaid_hours_are_deducted_over_173() -> None:
    """Three unpaid hours: 3 x 12.1318 = 36.40 deducted."""
    event = AbsenceEvent(date(2026, 3, 11), hours=Decimal(3))

    assert _event_item(event) == ("absence_deduction", Decimal("36.40"))
