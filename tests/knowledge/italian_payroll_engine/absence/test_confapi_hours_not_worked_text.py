"""Hours of Unionmeccanica-Confapi not worked, and sums taken off the pay.

Level 5 with one scatto: 2,285.84 a month in September 2026, 13.212948 an hour.
The caller states the hours of an absence and their pay.

- art. 58 bis (renewal of 4 June 2026, p. 30): from 2027 the sick days of a
  child up to four years, three a year, are paid at 50%, from 2028 at 80%:
  eight hours at 13.20 are 105.60, 52.80 of which are taken off;
- art. 74 (2017, p. 168): the suspension as a sanction, three days at most, 24
  hours at 13.212948 = 317.11;
- art. 16 (p. 89): who is late up to 15 minutes loses a quarter of an hour, up
  to 30 half an hour: 13.212948 / 4 = 3.30 and / 2 = 6.61;
- art. 58 (p. 142): the parental leave by the hour, an hour of pay 1/173: eight
  hours 105.70 off; the INPS indemnity, on its own base, and nothing of the
  firm;
- art. 70 (p. 164): the damages withheld by instalments of 10% of the pay at
  most, all that is left at the end.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import PersonalWithholding, PersonalWithholdingKind
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_HOUR = Decimal("2285.84") / 173


def test_a_sick_child_in_2027() -> None:
    """Half of the day is taken off."""
    event = AbsenceEvent(
        date(2027, 2, 9),
        Decimal(8),
        hourly_rate=Decimal("13.20"),
        working_days=1,
        reason="child_sickness",
    )
    assert run(2, event, year=2027).unpaid_absence_deduction == Decimal("52.80")


def test_the_suspension_as_a_sanction_takes_off_its_pay() -> None:
    """Three days, 24 hours."""
    suspension = AbsenceEvent(
        date(2026, 9, 8),
        Decimal(24),
        hourly_rate=_HOUR,
        end_date=date(2026, 9, 10),
        reason="disciplinary_suspension",
    )
    assert run(9, suspension).unpaid_absence_deduction == Decimal("317.11")


@pytest.mark.parametrize(
    ("hours", "taken"),
    [
        pytest.param("0.25", "3.30", id="up-to-15-minutes"),
        pytest.param("0.5", "6.61", id="up-to-30-minutes"),
    ],
)
def test_a_late_arrival(hours: str, taken: str) -> None:
    """The quarter or the half hour the caller states."""
    late = AbsenceEvent(date(2026, 9, 8), Decimal(hours), hourly_rate=_HOUR)
    assert run(9, late).unpaid_absence_deduction == Decimal(taken)


def test_the_parental_leave_by_the_hour() -> None:
    """Two half days: 8/173 of the pay off and no top-up."""
    leave = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 9, 7), Decimal(4)),
            LeaveHours(date(2026, 9, 8), Decimal(4)),
        ),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
    )
    result = run(9, leave)
    assert paid(result, "_abs") == Decimal("105.70")
    assert paid(result, "_intg") == Decimal(0)
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("ended", "taken"),
    [
        pytest.param(None, 200, id="month"),
        pytest.param(date(2026, 9, 30), 600, id="end"),
    ],
)
def test_the_damages_withheld_by_instalments(ended: date | None, taken: int) -> None:
    """The instalment stated in the month, all of it at the end."""
    damage = PersonalWithholding(
        "damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 9, 1),
        date(2026, 9, 1),
        Decimal(600),
        Decimal(200),
        whole_at_end=True,
    )
    result = run(9, ended=ended, withholdings=(damage,))
    withheld = [
        d.amount for d in result.decisions if d.inputs.get("withholding_id") == "damage"
    ]
    assert withheld == [Decimal(taken)]
    assert result.period_gross == run(9, ended=ended).period_gross
