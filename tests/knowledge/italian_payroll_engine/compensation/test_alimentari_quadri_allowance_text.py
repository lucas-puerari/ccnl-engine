"""Alimentari art. 23, PDF p. 64: the function allowance of the quadri.

"Ai Quadri viene riconosciuta una indennità di funzione nella misura di euro
100,00 mensili lorde non riassorbibili."  March 2026: a quadro of level
1S, the level the text reserves to the quadri, earns it; an impiegato of
level 1 does not.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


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
