"""FIPE, renewal of 5 June 2024, p. 3: the leave for gender violence.

"Sussistendo le condizioni di cui al comma 1 dell'art. 24 del d.lgs. citato e a
richiesta della lavoratrice, il congedo di cui al comma 1 sarà prorogato per
ulteriori 90 giorni con diritto al pagamento di un'indennità pari al 100% della
retribuzione di fatto."

Level 4 in March 2026, 1,652.69 a month in both files.  A day is 1,652.69 / 26 =
63.565; the INPS base of a day 1,652.69 x 14 / 12 / 30 = 64.2713.

- After 90 days, the five days of 2-6 March: 317.83 deducted and paid by the
  employer.
- After 89.5 days, 2 and 3 March: half a day of INPS, 32.14, and a day and a half
  of the employer: the day INPS shares is priced alone, 63.57 x 0.5 = 31.785, and
  added to the whole one, 63.57 + 31.785 = 95.355, 95.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import GenderViolenceLeaveEvent, InpsSicknessBase
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, MAIN, run

_CCNLS = pytest.mark.parametrize("ccnl", [MAIN, CATERING])


def _paid(ccnl: str, days: int, before: str) -> dict[str, list[Decimal]]:
    leave = GenderViolenceLeaveEvent(
        days=tuple(date(2026, 3, 2 + n) for n in range(days)),
        days_taken_before=Decimal(before),
        violence_base_pay=InpsSicknessBase(Decimal("1652.69"), Decimal(0)),
    )
    worker = {"category": WorkerCategory.IMPIEGATO}
    result = run(3, ccnl=ccnl, events=(leave,), employment=worker)
    kinds = ("maternity_item", "absence_integration_item", "absence_deduction")
    return {k: [i.amount for i in result.pay_items if i.kind == k] for k in kinds}


@_CCNLS
def test_the_ninety_days_added_are_paid_by_the_employer(ccnl: str) -> None:
    """Five days past the ninetieth are paid as worked."""
    assert _paid(ccnl, 5, "90") == {
        "maternity_item": [],
        "absence_integration_item": [Decimal("317.83")],
        "absence_deduction": [Decimal("317.83")],
    }


@_CCNLS
def test_the_ninetieth_day_is_split(ccnl: str) -> None:
    """INPS pays to the ninetieth day, the employer from there."""
    assert _paid(ccnl, 2, "89.5") == {
        "maternity_item": [Decimal("32.14")],
        "absence_integration_item": [Decimal("95.36")],
        "absence_deduction": [Decimal("127.13")],
    }


@_CCNLS
def test_a_day_past_the_ninety_added_is_refused(ccnl: str) -> None:
    """90 statutory days and 90 of the CCNL."""
    with pytest.raises(InvalidInputError, match="the 90 the CCNL adds"):
        _paid(ccnl, 1, "180")
