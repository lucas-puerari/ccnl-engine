"""The ratei a termination run liquidates when a parental leave cuts the 14th.

Turismo art. 161 c. 6 (ipotesi of 5 July 2024, PDF p. 46, sha256
a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b): the
parental leave accrues the quattordicesima only "A decorrere dal 1° dicembre
2027".  A worker of turismo-federalberghi hired on the first day of a year
leaves on 31 March; the regular March run liquidates both extra months.

- parental leave in March: 13th 3/12, 14th 2/12 (March accrues no 14th);
- the same leave in March 2028, past the cutoff: 3/12 each;
- a leave ending on 30 November 2027, with the worker leaving that day:
  November accrues no 14th; one starting on 1 December 2027 keeps it;
- a maternity leave in January paid at a 20% share of the rateo (a clause
  of ANASTE art. 45 c. 23, set here on the Turismo file) with the parental
  March: the 13th 2 + 0.2 = 2.2/12; the 14th, whose months without both
  leaves are February alone, 1 + 0.2 = 1.2/12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkEvent,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("turismo-federalberghi")
_TAKEN = ParentalLeaveTaken(0, 0, 0)


def _parental(first: date, last: date) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(first, last, date(2025, 1, 10), _TAKEN)


def _ratei(
    events: tuple[WorkEvent, ...], ended_on: date, ccnl: object = _CCNL
) -> dict[str, Decimal]:
    year, month = ended_on.year, ended_on.month
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=year, month=month),
        payment_date=date(year, month, 28),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        opening_state=PeriodState.zero(),
        events=events,
        run=PayrollRun.regular(year, month),
        employment_period=EmploymentPeriod(date(year, 1, 1), ended_on),
    )
    accruals = run_settlements(request, ccnl)  # type: ignore[arg-type]
    return {a.kind.value: a.accrued * a.scale for a in accruals}


def test_a_month_of_parental_leave_takes_a_twelfth_of_the_fourteenth_only() -> None:
    """The 13th keeps March, the 14th loses it."""
    leave = _parental(date(2026, 3, 1), date(2026, 3, 31))

    assert _ratei((leave,), date(2026, 3, 31)) == {
        "thirteenth": Decimal(3),
        "fourteenth": Decimal(2),
    }
    assert _ratei((), date(2026, 3, 31)) == {
        "thirteenth": Decimal(3),
        "fourteenth": Decimal(3),
    }


def test_a_leave_past_the_cutoff_keeps_the_fourteenth() -> None:
    """From 1 December 2027 the parental leave counts for the 14th."""
    leave = _parental(date(2028, 3, 1), date(2028, 3, 31))

    assert _ratei((leave,), date(2028, 3, 31)) == {
        "thirteenth": Decimal(3),
        "fourteenth": Decimal(3),
    }


@pytest.mark.parametrize(
    ("first", "last", "ended_on", "ratei"),
    [
        (
            date(2027, 11, 1),
            date(2027, 11, 30),
            date(2027, 11, 30),
            {"thirteenth": Decimal(11), "fourteenth": Decimal(4)},
        ),
        (
            date(2027, 12, 1),
            date(2027, 12, 31),
            date(2027, 12, 31),
            {"fourteenth": Decimal(6)},
        ),
    ],
)
def test_the_cutoff_day(
    first: date, last: date, ended_on: date, ratei: dict[str, Decimal]
) -> None:
    """November 2027 is lost to the 14th (July-October kept), December is not.

    A December termination pays the 13th on its own run: only the 14th is
    liquidated.
    """
    assert _ratei((_parental(first, last),), ended_on) == ratei


def test_a_maternity_share_counts_without_the_parental_days() -> None:
    """The months only a leave qualifies are paid at the share, March at none."""
    absence = _CCNL.work_rules.insured_absence  # type: ignore[union-attr]
    maternity = absence.maternity.model_copy(  # type: ignore[union-attr]
        update={"extra_month_share": Decimal("0.2")}
    )
    ccnl = _CCNL.model_copy(
        update={
            "work_rules": _CCNL.work_rules.model_copy(  # type: ignore[union-attr]
                update={
                    "insured_absence": absence.model_copy(  # type: ignore[union-attr]
                        update={"maternity": maternity}
                    )
                }
            )
        }
    )
    events = (
        MaternityLeaveEvent(date(2026, 1, 1), date(2026, 1, 31)),
        _parental(date(2026, 3, 1), date(2026, 3, 31)),
    )

    assert _ratei(events, date(2026, 3, 31), ccnl) == {
        "thirteenth": Decimal("2.2"),
        "fourteenth": Decimal("1.2"),
    }


def test_a_compulsory_leave_may_give_a_share_of_the_thirteenth_alone() -> None:
    """Farmacie arts. 62 and 63: March at a fifth in the 13th, at none in the 14th."""
    ccnl = load_ccnl("farmacie-private-h121")
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31))

    assert _ratei((leave,), date(2026, 3, 31), ccnl) == {
        "thirteenth": Decimal("2.2"),
        "fourteenth": Decimal(2),
    }
