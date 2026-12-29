"""Rest of the steel shift workers for the holidays worked past the seventh.

Metalmeccanica Federmeccanica, definitive text of 22 November 2025, Title III
art. 5 (p. 112): the shift workers "hanno diritto a godere di giornate di riposo
retribuito nel corso dell'anno solare a compenso delle festività individualmente
lavorate nello stesso periodo oltre il numero di 7".  The caller counts the
holidays; the days are held in the bucket of the days of permit.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import TerminationCause
from italian_payroll_engine.leave.balance.models import LeaveBalance
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

_REST = LeaveBucket.GIORNATE_PERMESSO
_TWO_DAYS = (LeaveBalance(_REST, 2026, Decimal(24), Decimal(0)),)


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_the_rest_is_held_taken_and_paid_at_the_end() -> None:
    """Nine holidays worked are two days: one taken in September, one left.

    The month of the rest is whole, 2,241.07.  The day left is paid at the end
    2,241.07 / 21.625 = 103.63.
    """
    taken = LeaveTakenEvent(date(2026, 9, 8), _REST, Decimal(1))
    month = run(9, taken, leave=_TWO_DAYS, subsector="steel")
    (left,) = (b for b in month.leave_balances if b.bucket is _REST)
    assert month.period_gross == Decimal("2241.07")
    assert left.residual_twelfths == Decimal(12)

    end = run(
        10,
        leave=(left,),
        subsector="steel",
        ended=date(2026, 10, 31),
        ended_by=TerminationCause.RESIGNATION,
    )
    assert paid(end, "leave_giornate_permesso_2026-10-regular") == Decimal("103.63")
