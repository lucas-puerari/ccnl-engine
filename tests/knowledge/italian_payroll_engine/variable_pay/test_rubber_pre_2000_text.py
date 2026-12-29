"""Signed base Art. 22 Norme transitorie c. 2, PDF p. 50.

"continuerà ad essere erogato 'ad personam' ai soli lavoratori in forza alla
data del 30 aprile 2000"; "Gli importi di cui sopra saranno corrisposti
diminuiti di una cifra pari a € 4,13 nel caso in cui il lavoratore interessato
usufruisca anche dell'indennità sostitutiva del premio di risultato". The
historical allowance must be stated by the caller; EUR 30 becomes 25.87 if
the substitute is also received. It was not a new uniform 2000 pay table.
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
    9,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    level="I",
    hired=date(1999, 1, 1),
)


@pytest.mark.parametrize(
    ("substitute", "monthly", "ninth_month"),
    [(False, "30", "30"), (True, "25.87", "25.87")],
    ids=["historical-alone", "with-result-substitute"],
)
def test_the_historical_amount_is_stated_net_of_the_substitute_reduction(
    substitute: bool, monthly: str, ninth_month: str
) -> None:
    """The caller supplies 30 or 30 minus 4.13; the engine pays the stated sum."""
    element = IndividualElement("cottimo_pre_2000", Decimal(monthly))
    with_element = run(elements=(element,), company_premium=substitute)
    without = run(company_premium=substitute)
    assert with_element.period_gross - without.period_gross == Decimal(ninth_month)
    assert sum(
        (
            item.amount
            for item in with_element.pay_items
            if "cottimo_pre_2000" in item.item_id
        ),
        Decimal(0),
    ) == Decimal(monthly)
