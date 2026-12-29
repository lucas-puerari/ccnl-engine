"""Commercio: art. 222 (cash allowance) and the sales operators' levels, 2026 text.

Art. 222 (PDF pp. 230-231): to the staff "normalmente adibito ad operazioni
di cassa con carattere di continuità" with full responsibility for the till,
"un'indennità di cassa e di maneggio di denaro nella misura del 5% [...]
della paga base nazionale conglobata di cui all'art. 216", which art. 210
lists apart from the contingenza.  Level 4 in March 2026: 5% of 1257.46 =
62.87; a worker without the role has none.  Protocol 1 art. 1 (PDF p. 491):
the operatore di vendita of 1a categoria is an impiegato di concetto, of 2a
an impiegato d'ordine: levels OV1 and OV2, with minimums of their own.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_SLUG = "commercio-confcommercio"


def _cash(level: str, roles: frozenset[str]) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_SLUG,
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=roles,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return sum(
        (
            i.amount
            for i in result.pay_items
            if getattr(i, "allowance_code", "") == "IND_CASSA"
        ),
        Decimal(0),
    )


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "roles", "amount"),
    [
        ("4", frozenset({"cassiere"}), "62.87"),
        ("4", frozenset(), "0"),
    ],
    ids=["cashier", "no-role"],
)
def test_the_cash_allowance_of_art_222(
    level: str, roles: frozenset[str], amount: str
) -> None:
    """5% of the paga base alone, to the cashier only."""
    assert _cash(level, roles) == Decimal(amount)


@pytest.mark.census("commercio-confcommercio")
def test_the_sales_operators_are_impiegati_of_two_levels() -> None:
    """Protocol 1 art. 1: 1a categoria di concetto above 2a d'ordine."""
    levels = {level.code: level for level in load_ccnl(_SLUG).levels}

    assert levels["OV1"].description == "Operatore di vendita di I categoria"
    assert levels["OV2"].description == "Operatore di vendita di II categoria"
    day = date(2026, 3, 1)
    assert levels["OV1"].base_salary.value_at(day) > levels["OV2"].base_salary.value_at(
        day
    )
