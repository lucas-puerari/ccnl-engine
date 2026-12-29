"""Servizi postali in appalto art. 34 c. 3: the integrative allowance.

"L'importo di cui al presente articolo costituisce formale 'elemento di
garanzia retributiva' da erogare ai lavoratori a tempo indeterminato
dipendenti da aziende prive di contrattazione di secondo livello": paid to a
permanent worker of an employer without second-level bargaining; neither to
a fixed-term worker nor where the employer has it.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.contract.types import Permanent
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _allowances(contract: Permanent | FixedTerm, *, premium: bool) -> set[str]:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=premium),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="servizi-postali-appalto-fise",
        level_code="3",
        opening_state=PeriodState.zero(),
        contract_type=contract,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    return {
        str(getattr(item, "allowance_code", ""))
        for item in result.pay_items
        if getattr(item, "allowance_code", None)
    }


@pytest.mark.parametrize(
    ("contract", "premium", "paid"),
    [
        (Permanent(), False, True),
        (FixedTerm(), False, False),
        (Permanent(), True, False),
    ],
    ids=["permanent", "fixed-term", "second-level"],
)
def test_the_guarantee_element_of_the_permanent_workers(
    contract: Permanent | FixedTerm, premium: bool, paid: bool
) -> None:
    """IND-INT for a permanent worker of an employer without second level."""
    assert ("IND-INT" in _allowances(contract, premium=premium)) is paid
