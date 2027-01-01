"""The average commissions of the extra months and of a producer's floor.

ABI art. 51 c. 4 adds 40% of the monthly equivalent of the flat mission
payments to the thirteenth; ASSIV art. 34 pays a producer at least the table of
the level, here as the ferie and the extra months of the year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_PRODUCER = frozenset({"produttore_esattore"})
_PAYDAY = date(2026, 3, 27)


@pytest.mark.parametrize("paid_on", [_PAYDAY, date(2026, 4, 10)])
def test_the_ferie_of_march_do_not_follow_the_payment_date(paid_on: date) -> None:
    """The producer is paid the table, so a day of ferie adds nothing to it."""
    ferie = LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.FERIE, Decimal(1))

    assert _march_gross(paid_on, ferie) == _march_gross(_PAYDAY)


def _march_gross(paid_on: date, *events: LeaveTakenEvent) -> Decimal:
    return commercio_run(
        *events,
        month=3,
        payment_date=paid_on,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=_PRODUCER,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(commission=CommissionFacts(year_average=Decimal(1000))),
    ).period_gross
