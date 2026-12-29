"""Agenzie marittime art. 17 (CCNL 2021, pp. 22-23): holidays on a Sunday.

"Per le festività di cui al punto b) cadenti di domenica o di sabato o altre
festività è dovuto, in aggiunta alla retribuzione mensile la retribuzione
globale di una giornata, calcolata in base ad un ventiduesimo di quella
mensile"; "qualsiasi variazione anche in aumento, stabilita dall'autorità
nell'elenco dei giorni festivi si intenderà riportata nell'elenco": 4
October, a national holiday from 2026 (L. 151/2025), is one.

Level 4 impiegato, 2026: April 2137.70, Easter (Sunday 5) and 25 April
(Saturday), 2 x 97.17; October 2177.70, Sunday 4 October, 98.99; November,
All Saints and the 4 November on Sunday 1, 2 x 98.99; December, Santo
Stefano on Saturday 26, 98.99.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("agenzie-marittime-i481")


@pytest.mark.parametrize(
    ("month", "paid"),
    [
        (4, [(Decimal("194.34"), Decimal(2))]),
        (10, [(Decimal("98.99"), Decimal(1))]),
        (11, [(Decimal("197.97"), Decimal(2))]),
        (12, [(Decimal("98.99"), Decimal(1))]),
    ],
    ids=["easter-and-saturday", "fourth-october", "november", "santo-stefano"],
)
def test_a_holiday_on_sunday_or_saturday_pays_a_22nd(
    month: int, paid: list[tuple[Decimal, Decimal]]
) -> None:
    """1/22 of the monthly pay for each listed holiday on a Sunday or Saturday."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="agenzie-marittime-i481",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert [
        (i.amount, i.quantity)
        for i in result.pay_items
        if i.item_id.startswith("sunday_holiday_")
    ] == paid
