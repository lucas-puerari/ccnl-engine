"""Confapi, art. 32 (pp. 104-105): the holiday falling in a sickness.

The firm brings the day to "l'intera retribuzione globale"; the ordinary days
of art. 55 (p. 138) reach the "trattamento economico complessivo netto".  So
the INPS share of the holiday is taken as it is, not divided by one less the
9.49% the worker pays (9.19 + 0.30).

Level 5 from 2025, an operaio of a firm of 20 employees.  April 2026: 2,195.87
and EDR 10.33, 2,206.20 / 26 = 84.854 a day, INPS 42.427.  Sick from 1 to 10
April: three days of carenza, then six at half pay, Easter Monday among them:
- 4 April: 84.854 - 42.427 / 0.9051 = 37.98;
- 6 April: 84.854 - 42.427 = 42.43 (37.98 on the net reading);
- 7 to 10 April: 339.42 - 169.71 / 0.9051 = 151.91;
- 232.32 in all, 227.87 on the net reading.

Sick from 1 to 5 June, 2,256.20 / 26 = 86.777 a day: 2 June is in the carenza,
already paid whole.  The 4th and the 5th: 173.55 - 86.78 / 0.9051 = 77.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_HIRED = date(2025, 1, 1)


@pytest.mark.census("metalmeccanico-confapi")
@pytest.mark.parametrize(
    ("start", "end", "amount"),
    [
        pytest.param(date(2026, 4, 1), date(2026, 4, 10), "232.32", id="easter-monday"),
        pytest.param(date(2026, 6, 1), date(2026, 6, 5), "77.68", id="in-the-carenza"),
    ],
)
def test_the_holiday_reaches_the_gross_pay(start: date, end: date, amount: str) -> None:
    """The gross pay of the day less what the INPS pays."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, start.month),
            payment_date=date(2026, start.month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-confapi",
                level_code="5",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(SicknessEpisode("s", start, end),)),
        )
    )

    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_intg"))
    assert paid == Decimal(amount)
