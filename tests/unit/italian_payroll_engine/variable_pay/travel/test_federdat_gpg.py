"""Hand oracle: the night allowance and the trasferta of the Vigilanza FEDERDAT GPG.

CCNL of 4 May 2023, art. 104 (renewal of 9 July 2026, art. 121): a daily
night allowance by the service, 5.61 in the zona stradale and trasporto
scorta valori, 4.18 in the piantonamento fisso, sala conta and centrale
operativa.  Art. 100 of the renewal: a trasferta pays 30% of the daily
normale retribuzione, the monthly over 26.  Level IV, March 2026: 1,338.85
x 0.30 / 26 = 15.45 a day.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.variable_pay.travel.models import TravelTerms

pytestmark = pytest.mark.census("vigilanza-privata-federdat-gpg")


@pytest.mark.parametrize(
    ("base", "monthly"), [("minimum", "1000"), ("normal", "1100"), ("pay", "1300")]
)
def test_each_base_takes_its_monthly_pay(base: str, monthly: str) -> None:
    """The minimum, the minimum with the scatti, or the whole pay of fact."""
    terms = TravelTerms(None, "r", Decimal(1000), Decimal(1300), Decimal(1100))
    assert terms.monthly(base) == Decimal(monthly)
