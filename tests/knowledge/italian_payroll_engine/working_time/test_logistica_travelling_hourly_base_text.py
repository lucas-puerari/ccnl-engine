"""Logistica viaggiante: the monthly pay the hourly quota divides, March 2026.

Art. 61 c. 1 (pp. 85-86) lists the elements of the retribuzione: the minimo
(with the EPA), the scatti, the elemento distinto of comma 8 "per i
lavoratori in servizio alla data del 26 gennaio 2011", and others.  The EDR
of the 18 May 2021 agreement "non avrà incidenza su alcun istituto
contrattuale" (p. 83).  Art. 13 c. 8: the hour is the month over 168;
art. 12 c. 4: Sunday work of the travelling staff at 50%.

Level C3, eight Sunday hours:
- hired in 2026: 2021.61 / 168 x 50% x 8 = 48.13;
- hired on 1 March 2010: five bienni of 24.79 (art. 11, p. 41) = 123.95
  and the EDR 2011 of 10.00 (p. 85): (2021.61 + 123.95 + 10.00) / 168 x
  50% x 8 = 51.32.  The EDR 2021 of 10.04 is paid but not in the quota.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("logistica-trasporto-confetra-viaggiante")


def _run(hired: date) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="logistica-trasporto-confetra-viaggiante",
            roles=frozenset(),
            level_code="C3",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            events=(HolidayWorkEvent(date(2026, 3, 15), hours=Decimal(8)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.parametrize(
    ("hired", "monthly", "amount"),
    [
        (date(2026, 1, 1), "2021.61", "48.13"),
        (date(2010, 3, 1), "2155.56", "51.32"),
    ],
    ids=["hired-2026", "in-service-before-2011"],
)
def test_the_quota_counts_the_listed_elements(
    hired: date, monthly: str, amount: str
) -> None:
    """Minimo, scatti and the EDR 2011 make the month; the EDR 2021 stays out."""
    result = _run(hired)
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "holiday_work" and d.reason_code == "ccnl_supplement_applied"
    )
    paid = {i.item_id.split("_2026")[0] for i in result.pay_items}

    assert decision.amount == Decimal(amount)
    assert decision.inputs["hourly_base_monthly"] == Decimal(monthly)
    assert "hourly_base[EDR_2021]" not in decision.inputs
    assert "allowance_EDR_2021" in paid
