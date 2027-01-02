"""Servizi ambientali: union dues, fines and the months of a short service.

- Art. 58, 2 c. 2 (p. 143): "1% della retribuzione base parametrale per
  quattordici mensilità": 21.49 at C1, 1% of 2148.77.
- Art. 68 c. 1 b (p. 169) and art. 27 (p. 92): a fine of at most four hours of
  the base pay, 4 x 2148.77 / 169 = 50.86.
- Art. 5 c. 12 (p. 19): at the end of a probation the 13th, the 14th and the
  leave count a fraction of fifteen calendar days as a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PeriodState,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip, worker
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_DAY = date(2026, 9, 8)


@pytest.mark.parametrize(
    "run",
    [
        PayrollRun.regular(2026, 9),
        PayrollRun.thirteenth(2026, 12),
        PayrollRun.fourteenth(2026, 6),
    ],
    ids=["month", "thirteenth", "fourteenth"],
)
def test_the_dues_of_a_member(run: PayrollRun) -> None:
    """P. 143: 21.49 in each of the fourteen months, from the net."""
    plain, paid = (
        ENGINE.calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, run.month, 20),
                employment=worker(union_dues_from=since),
                employer=EMPLOYER,
                facts=PeriodFacts(),
                opening_state=PeriodState.zero(),
            )
        )
        for since in (None, date(2026, 1, 1))
    )
    assert plain.period_net - paid.period_net == Decimal("21.49")
    assert plain.period_gross == paid.period_gross


@pytest.mark.parametrize(
    ("fine", "withheld"),
    [("40.00", "40.00"), ("50.86", "50.86"), ("50.87", "50.86"), ("60.00", "50.86")],
)
def test_a_fine(fine: str, withheld: str) -> None:
    """P. 169: "multa non superiore a 4 ore di retribuzione"."""
    plain = payslip(9)
    fined = payslip(9, None, DisciplinaryFineEvent(_DAY, Decimal(fine)))
    assert plain.period_net - fined.period_net == Decimal(withheld)
    above = {i.code for i in fined.issues} & {"disciplinary_fine_above_cap"}
    assert bool(above) == (fine > withheld)


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
@pytest.mark.parametrize(
    ("last", "thirteenth", "fourteenth", "leave"),
    [(14, "359.85", "358.13", 0), (15, "539.77", "537.19", 22)],
    ids=["fourteen_days", "fifteen_days"],
)
def test_the_fraction_of_a_month_at_the_end_of_a_probation(
    cause: TerminationCause, last: int, thirteenth: str, fourteenth: str, leave: int
) -> None:
    """P. 19 c. 12, hired on 1 March: two or three twelfths in May.

    2159.10 (base and EDR) and 2148.77 x 2/12 or 3/12; the leave of May is one
    twelfth of 22 days or nothing.
    """
    hired, ended = date(2026, 3, 1), date(2026, 5, last)
    period = EmploymentPeriod(
        hired, ended, ended_by=cause, probation_until=date(2026, 5, 29)
    )
    result = payslip(5, worker(hired=hired, employment_period=period))
    paid = {i.item_id: i.amount for i in result.pay_items}
    assert paid["extra_month_thirteenth_2026-05-regular"] == Decimal(thirteenth)
    assert paid["extra_month_fourteenth_2026-05-regular"] == Decimal(fourteenth)
    (ferie,) = [b for b in result.leave_balances or () if b.bucket.value == "ferie"]
    assert ferie.accrued_twelfths == leave
