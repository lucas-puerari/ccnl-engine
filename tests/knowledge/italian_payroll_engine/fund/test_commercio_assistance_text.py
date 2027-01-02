"""Commercio art. 259: the contributo di assistenza contrattuale.

2026 text, PDF pp. 249-250: the employers and their workers owe it, and "Le
misure contributive annuali" are left to separate agreements.  The rates here
are an example the employer states, not a figure of the contract: 0.50% and
0.05% of the minimum of a level 4, 1,257.46 + 524.22 = 1,781.68, are 8.91 and
0.89.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import FundRate, FundRateBase
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("commercio-confcommercio")

_FUND = "ascom_covelco"
_RATE = FundRate(Decimal("0.005"), Decimal("0.0005"), FundRateBase.MINIMUM)


@pytest.mark.parametrize(
    ("named", "shares"),
    [(True, ["0.89", "8.91"]), (False, [])],
    ids=["named", "not-named"],
)
def test_the_contribution_the_employer_names(named: bool, shares: list[str]) -> None:
    """Posted only when the employer names the fund."""
    funds = frozenset({"ebt", "fondo_est"} | ({_FUND} if named else set()))
    result = commercio_run(
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=funds,
            fund_rates={_FUND: _RATE},
        )
    )

    assert sorted(amounts(result, _FUND), key=Decimal) == [Decimal(s) for s in shares]
