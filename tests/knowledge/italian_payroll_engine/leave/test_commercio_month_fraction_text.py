"""Commercio Confcommercio arts. 161, 165 and 208, the months served in part.

Art. 208 (2026 text, PDF p. 222): "le frazioni di anno saranno computate, a
tutti gli effetti contrattuali, per dodicesimi, computandosi come mese intero
le frazioni di mese superiori o uguali a 15 giorni."  It counts the twelfths
of the ferie of art. 165 (PDF p. 190) and of the permits of art. 161 (PDF p.
187), "non computandosi, a tal fine, i periodi in cui non è dovuta, a carico
del datore di lavoro, retribuzione".

A month is worth 26 / 12 = 2.1667 days of ferie, 72 / 12 = 6 hours of ROL in
a firm of 20 and 32 / 12 = 2.6667 hours of ex festività.  Level IV, hired in
2020, March 2026 at 1,823.00:

- the end of the employment on 20 March (20 days) pays them: ferie 2.1667 x
  1,823.00 / 26 = 151.92, ROL 6 x 1,823.00 / 168 = 65.11, ex festività
  28.94;
- the end on 14 March (14 days) credits nothing, on the 15th the month;
- a hire on 17 March (15 days) credits the month, on the 18th nothing;
- two days unpaid leave 29 days, which keep the month; seventeen leave 14,
  which lose it;
- the operatori di vendita count alike (art. 6 of their protocol, PDF p.
  495, has the words of art. 161; the general rules hold for the ferie).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.results import PeriodResult  # noqa: TC001
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_HIRED = date(2020, 1, 1)


def _months(result: PeriodResult, bucket: LeaveBucket, year: int) -> Decimal:
    """Return the months the run credits to ``bucket``.

    Returns:
        The twelfths accrued over the yearly ``year`` days or hours.
    """
    (balance,) = [b for b in result.leave_balances if b.bucket is bucket]
    return (Decimal(balance.accrued) * 12 / year).quantize(Decimal("0.01"))


def _ended(day: int) -> EmploymentPeriod:
    return EmploymentPeriod(
        _HIRED, date(2026, 3, day), ended_by=TerminationCause.RESIGNATION
    )


@pytest.mark.census("commercio-confcommercio")
def test_the_residual_leave_of_a_worker_who_leaves_on_the_twentieth() -> None:
    """151.92 of ferie, 65.11 of ROL and 28.94 of ex festività."""
    result = commercio_run(employment_period=_ended(20))

    assert amounts(result, "leave_ferie") == [Decimal("151.92")]
    assert amounts(result, "leave_rol") == [Decimal("65.11")]
    assert amounts(result, "leave_ex_festivita") == [Decimal("28.94")]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("level", ["4", "OV1"], ids=["4", "OV1"])
@pytest.mark.parametrize(
    ("period", "months"),
    [
        (_ended(14), 0),
        (_ended(15), 1),
        (EmploymentPeriod(date(2026, 3, 17), None), 1),
        (EmploymentPeriod(date(2026, 3, 18), None), 0),
    ],
    ids=["end-14", "end-15", "hire-17", "hire-18"],
)
def test_fifteen_days_of_a_month_count_as_the_month(
    level: str, period: EmploymentPeriod, months: int
) -> None:
    """Fifteen days make the month for the ferie and the ex festività."""
    result = commercio_run(level_code=level, employment_period=period)

    assert _months(result, LeaveBucket.FERIE, 26) == months
    assert _months(result, LeaveBucket.EX_FESTIVITA, 32) == months


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("last", "working", "months"), [(3, 2, 1), (18, 13, 0)], ids=["2-days", "17-days"]
)
def test_an_unpaid_absence_takes_its_own_days_only(
    last: int, working: int, months: int
) -> None:
    """29 days left keep the month in every bucket, 14 lose it."""
    absence = AbsenceEvent(
        date(2026, 3, 2),
        Decimal(8 * working),
        end_date=date(2026, 3, last),
        working_days=working,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = commercio_run(absence)

    assert _months(result, LeaveBucket.FERIE, 26) == months
    assert _months(result, LeaveBucket.ROL, 72) == months
    assert _months(result, LeaveBucket.EX_FESTIVITA, 32) == months
