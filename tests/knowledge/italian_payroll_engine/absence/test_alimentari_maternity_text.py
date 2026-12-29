"""Alimentari art. 46, PDF p. 107: the maternity top-up for five months.

"la lavoratrice riceverà inoltre un trattamento di assistenza, ad
integrazione di quello di legge, fino a raggiungere il 100% della
retribuzione mensile di fatto netta per i primi cinque mesi di assenza
obbligatoria."

Level 3 operaio, monthly 2184.22, leave from 1 March 2026; the month before
paid 1500.00 over 26 days, so the INPS 80% (1678.77 a month) falls short of
the net pay.  The INPS indemnity bears no contributions, so it is grossed up
at the worker's 9.49% before the subtraction:
- March: 2184.22 - 1678.77 / 0.9051 = 329.43;
- July: the five months end on 31 July, so 329.43 again;
- August: nothing.
On the pay of the run alone the INPS indemnity already exceeds the net pay
and the top-up is nothing.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

_LOWER = InpsSicknessBase(Decimal("1500.00"), Decimal(0), paid_days=26)


def _month(month: int, base: InpsSicknessBase | None) -> dict[str, object]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector="carni"),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="alimentari-federalimentare",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            events=(
                MaternityLeaveEvent(
                    date(2026, 3, 1), date(2026, 8, 31), maternity_base_pay=base
                ),
            ),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = [d for d in result.decisions if d.capability == "maternity_leave"]
    return {k: decision.inputs[k] for k in ("deduction", "indemnity", "integration")}


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("month", "integration"),
    [(3, Decimal("329.43")), (7, Decimal("329.43")), (8, Decimal(0))],
    ids=["march", "july", "august"],
)
def test_the_top_up_reaches_the_net_pay_for_five_months(
    month: int, integration: Decimal
) -> None:
    """100% of the net pay for the first five months, nothing after."""
    assert _month(month, _LOWER) == {
        "deduction": Decimal("2184.22"),
        "indemnity": Decimal("1678.77"),
        "integration": integration,
    }


@pytest.mark.census("alimentari-federalimentare")
def test_no_top_up_when_the_indemnity_covers_the_net_pay() -> None:
    """80% of the pay with the extra months, free of contributions, is more."""
    assert _month(3, None)["integration"] == Decimal(0)
