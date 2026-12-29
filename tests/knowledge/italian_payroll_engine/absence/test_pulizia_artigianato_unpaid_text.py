"""Pulizia artigianato: the days without pay, the rests of a parent, two levels.

- Art. 47 of the renewal of 27 October 2022 (p. 25): a suspension "fino a un
  massimo di 5 giorni".
- Art. 44 of the CCNL of 18 September 2014 (p. 26): four months without pay after
  the time the place is kept, "senza maturazione di alcun istituto contrattuale".
- Art. 45 of the renewal of 2022 (p. 15): the two hours of rest a day in the first
  year of the child.
- Art. 16 of the CCNL of 2014 (p. 10): for the time of the higher duties "il
  trattamento corrispondente all'attività svolta".
- Art. 35 of the renewal of 17 December 2025 (p. 6): an advance on the increases
  "verrà assorbito fino a concorrenza" of the 40.00 of January 2026.

Level 5 in March 2026, 1,444.26: a day of a 22nd is 65.65, an hour 8.348324.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent, LeaveHours, NursingRestEvent
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"
_WEEK = tuple(date(2026, 3, day) for day in range(9, 14))


def test_a_suspension_of_five_days() -> None:
    """1,444.26 x 5 / 22 = 328.24."""
    days = AbsenceEvent(
        _WEEK[0],
        Decimal(40),
        end_date=_WEEK[-1],
        working_days=5,
        reason="disciplinary_suspension",
        suspends_accrual=False,
    )
    result = commercio_run(days, ccnl_id=_ID, level_code="5", full_time_week_days=5)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("328.24")]


def test_a_month_of_the_leave_after_the_illness() -> None:
    """March 2026: nothing to pay, no twelfth of the tredicesima nor of the leave."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = commercio_run(leave, ccnl_id=_ID, level_code="5", full_time_week_days=5)
    accrual = result.closing_state.accrual

    assert result.period_net == Decimal(0)
    assert amounts(result, "tfr") == [Decimal(0)]
    assert {b.accrued_twelfths for b in accrual.leave.balances} == {Decimal(0)}
    assert [w.matured for w in accrual.extra_month_windows] == [Decimal(2)]


def test_the_two_hours_of_rest_of_a_parent() -> None:
    """Ten hours, 83.48, off the pay and back from INPS."""
    rests = tuple(LeaveHours(day, Decimal(2)) for day in _WEEK)
    result = commercio_run(
        NursingRestEvent(rests, date(2025, 6, 1)), ccnl_id=_ID, level_code="5"
    )
    found = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}

    assert (found["abs"], found["inps"]) == (Decimal("83.48"), Decimal("83.48"))


@pytest.mark.parametrize(("advance", "left"), [("60", "20"), ("40", "0")])
def test_an_advance_on_the_increases(advance: str, left: str) -> None:
    """What passes the 40.00 of level 5 stays, absorbed by the next increases."""
    element = IndividualElement(
        "afac", Decimal(advance), absorbable=True, as_of=date(2025, 12, 31)
    )
    result = commercio_run(ccnl_id=_ID, level_code="5", individual_elements=(element,))

    assert result.period_gross == Decimal("1444.26") + Decimal(left)


def test_ten_days_of_higher_duties() -> None:
    """Level 6, from 10 to 20 March 2026 at level 5, by 26ths.

    1,257.07 x 7 / 26 + 1,304.97 x 10 / 26 + 1,257.07 x 9 / 26 = 1,275.49.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_ID,
            level_code="6",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 1, 1), None),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "6"),
                MonthSegment(date(2026, 3, 10), "5"),
                MonthSegment(date(2026, 3, 21), "6"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert amounts(result, "base_salary") == [Decimal("1275.49")]
