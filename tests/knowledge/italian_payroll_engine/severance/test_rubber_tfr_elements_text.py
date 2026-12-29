"""Signed base Art. 57, PDF p. 87: the closed list for the TFR.

Art. 57 says 'indennità sostitutiva del premio di risultato di cui al
comma 5 e al comma 6'. The monthly minimum, Art. 24 substitute,
shift ad personam and mensa enter.
Reimbursements do not. For level I January 2026: 1,614.73 + 30.00 =
1,644.73; with EUR 80 shift retention and EUR 20 meal allowance the base
becomes 1,744.73. A EUR 20 reimbursement leaves that base unchanged.
"""

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
run = partial(
    _run,
    1,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    hired=date(2026, 1, 1),
    level="I",
    company_premium=False,
)


def test_shift_retention_and_meal_pay_enter_the_closed_tfr_base() -> None:
    """The caller states the two listed elements and an unlisted reimbursement."""
    elements = (
        IndividualElement("ad_personam_turni", Decimal(80)),
        IndividualElement("indennita_mensa", Decimal(20)),
        IndividualElement("rimborso_spese", Decimal(20), tfr_relevant=False),
    )
    result = run(elements=elements)
    (decision,) = (d for d in result.decisions if d.capability == "tfr")

    listed = sum(map(Decimal, ("1614.73", "30", "80", "20")))
    assert listed == Decimal("1744.73")
    assert Decimal(str(decision.inputs["base"])) == Decimal("1744.73")
    assert result.period_gross == Decimal("1764.73")
