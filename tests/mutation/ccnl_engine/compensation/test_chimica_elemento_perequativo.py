"""Chimica: the elemento perequativo of an employer without a premio.

Renewal of 15/10/2015, p. 9: the firms "nelle quali non è contrattato il
premio di partecipazione" apply the premio variabile PMI or, "in qualità di
elemento perequativo", the table of p. 22: from 1/1/2018 D 31, A 41.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId


def _gross(level: str, *, premium: bool) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=premium
            ),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result.period_gross


@pytest.mark.parametrize(("level", "amount"), [("D1", "31"), ("A1", "41"), ("F", "21")])
def test_an_employer_without_a_premio_pays_it(level: str, amount: str) -> None:
    """The category amount on top of the pay of an employer with a premio."""
    without = _gross(level, premium=False)
    assert without - _gross(level, premium=True) == Decimal(amount)
