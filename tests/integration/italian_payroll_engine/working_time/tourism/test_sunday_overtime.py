"""The credit of the tourism on the overtime of an ordinary Sunday.

L. 199/2025 art. 1 c. 18: 15% of the pay of the overtime "effettuate nei giorni
festivi"; L. 260/1949 art. 2 counts "tutte le domeniche" among them.

Turismo Federalberghi level 4, March 2026, two overtime hours on Sunday 8
March, the rest on another day: 1660.69 / 172 = 9.6552 an hour, x 2 x 1.30
(CCNL 2010 art. 219 c. 1) = 25.10; 15% = 3.77 on top of the net.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.run.types import PeriodId


def _run(kind: OvertimeKind, *, requested: bool = True) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(20), activity=EmployerActivity.TOURISM
            ),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(OvertimeEvent(date(2026, 3, 8), Decimal(2), kind=kind),),
            prior_year=PriorYearTaxFacts(
                employment_income=Decimal(30_000),
                special_supplement_requested=requested,
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.parametrize(
    ("kind", "credited"),
    [(OvertimeKind.SUNDAY, ["3.77"]), (OvertimeKind.WEEKDAY, [])],
)
def test_sunday_overtime_stated_as_such_takes_the_credit(
    kind: OvertimeKind, credited: list[str]
) -> None:
    """25.10 either way; 3.77 only when the caller says it was a Sunday."""
    paid, none = _run(kind), _run(kind, requested=False)

    assert Decimal("25.10") in {e.amount for e in paid.ledger_entries}
    assert [
        e.amount for e in paid.ledger_entries if e.account is AccountKind.CREDITS
    ] == [Decimal(c) for c in credited]
    assert paid.period_net - none.period_net == sum(map(Decimal, credited), Decimal(0))
