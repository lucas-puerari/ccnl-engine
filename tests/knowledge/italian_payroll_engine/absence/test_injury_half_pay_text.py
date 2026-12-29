"""The month of a work injury in which the full pay becomes half pay.

Five CCNLs pay the whole pay and then half of it, the INAIL indemnity
included.  In the half-pay days INAIL, at 60% or 75%, pays more than the half
by itself.  No text settles whether the difference is by band or by month.  By
the general criterion the excess is not set against the top-up of the full-pay
days of the same month; the month as a whole would give no top-up.

Injury on Friday 9 January 2026, worker hired on 1 January 2025. The
INAIL daily base includes extra months: x 14 / 12 for Allevatori, x 13 / 12
for Chimica.  Logistica and Autoscuole keep those twelfths apart by their own
clause: their indemnity is of the monthly pay alone.

- Logistica art. 63 (pp. 88-89), level 3, "3 mesi" of full pay: to 9 April,
  day 90.  The first nine days of April hold seven of its 22 working days,
  1,946.84 x 7 / 22 = 619.45. INAIL pays 60% of nine days,
  1,946.84 / 168 x 39 / 6 x 0.6 x 9 = 406.75.  The top-up is 212.70.
- Chimica art. 40, level E1: seven of the 175 / 8 days of the month,
  2,114.28 / 21.875 x 7 = 676.57, less nine days at 60%, 2,114.28 / 175 x 40 /
  6 x 0.6 x 9 x 13 / 12 = 471.18, which stand for 471.18 / 0.9051 = 520.59.
- Allevatori art. 26 (p. 30), "sei mesi di retribuzione intera": 183 days, to
  11 July: 1,895.67 x 10 / 26 = 729.10 less eleven days of INAIL at 75%,
  1,895.67 / 164.67 x 38 / 6 x 0.75 x 11 x 14 / 12 = 701.75, is 27.35.
- Autoscuole art. 23 D (p. 25), level 3, to 9 April: 1,437.20 x 7 / 22 =
  457.30 less 304.35 / 0.902433 = 337.25 is 120.05. C. 2 tops up "per differenza,
  nell'ambito dei singoli periodi di retribuzione mensile": to net each band
  on its days is our reading, by the general criterion. The month as a whole
  would give no top-up.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_INJURED = date(2026, 1, 9)


def _top_up(ccnl_id: str, level: str, category: str, month: int, end: date) -> Decimal:
    result = commercio_run(
        WorkInjuryEvent(_INJURED, end),
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory(category),
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_evt0_intg")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "last_full_day", "amount"),
    [
        ("logistica-trasporto-confetra", "3", "operaio", 90, "212.70"),
        ("logistica-trasporto-confetra-viaggiante", "H1", "operaio", 90, "205.96"),
        ("chimica-farmaceutica-federchimica", "E1", "operaio", 90, "155.99"),
        ("autoscuole-unasca", "3", "impiegato", 90, "120.05"),
        ("organizzazioni-allevatori-aia", "2/3", "impiegato", 183, "27.35"),
    ],
)
def test_the_half_pay_days_leave_the_top_up_of_the_full_ones(
    ccnl_id: str, level: str, category: str, last_full_day: int, amount: str
) -> None:
    """The same top-up whether the injury ends with the full pay or goes on."""
    full_until = date.fromordinal(_INJURED.toordinal() + last_full_day)
    month = full_until.month
    short, long = (
        _top_up(ccnl_id, level, category, month, end)
        for end in (full_until, date(2026, 12, 31))
    )

    assert short == long == Decimal(amount)
