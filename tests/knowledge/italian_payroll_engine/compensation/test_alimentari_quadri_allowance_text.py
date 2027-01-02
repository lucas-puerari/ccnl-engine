"""Alimentari art. 23, PDF p. 64: the function allowance of the quadri.

"Ai Quadri viene riconosciuta una indennità di funzione nella misura di euro
100,00 mensili lorde non riassorbibili."  March 2026: a quadro of level
1S, the level the text reserves to the quadri, earns it; an impiegato of
level 1 does not.

Art. 73, p. 152: the TFR base is "composta esclusivamente dalle somme erogate
a specifico titolo di" a list that does not name the allowance, and names the
"13° e 14° mensilità".  March: (2770.85 + 545.72 + 10.33 + 151.11) / 13.5 =
257.63, less 0.50% of 3578 = 17.89, 239.74; the 14th of June, with the 100.00
and without the EDR: 3567.68 / 13.5 = 264.27, less 17.84, 246.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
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
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("level", "roles", "category", "amount"),
    [
        ("1S", frozenset({"quadro"}), WorkerCategory.QUADRO, Decimal("100.00")),
        ("1", frozenset(), WorkerCategory.IMPIEGATO, None),
    ],
    ids=["quadro", "impiegato"],
)
def test_the_quadri_take_100_euro_a_month(
    level: str, roles: frozenset[str], category: WorkerCategory, amount: Decimal | None
) -> None:
    """100.00 EUR a month to the quadro alone."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector="carni"),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="alimentari-federalimentare",
            level_code=level,
            category=category,
            roles=roles,
            opening_state=PeriodState.zero(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    found = [i.amount for i in result.pay_items if "IND_FUNZIONE_QUADRO" in i.item_id]

    assert found == ([] if amount is None else [amount])


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("run", "accrual"),
    [
        (PayrollRun.regular(2026, 3), "239.74"),
        (PayrollRun.fourteenth(2026, 6), "246.43"),
    ],
    ids=["march", "fourteenth"],
)
def test_the_allowance_is_in_the_tfr_of_the_extra_months_alone(
    run: PayrollRun, accrual: str
) -> None:
    """Out of the base month by month, in it with the 13th and the 14th."""
    result = commercio_run(
        run=run,
        payment_date=date(2026, run.month, 27),
        ccnl_id="alimentari-federalimentare",
        level_code="1S",
        category=WorkerCategory.QUADRO,
        roles=frozenset({"quadro"}),
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
    )
    assert [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")] == [
        Decimal(accrual)
    ]
