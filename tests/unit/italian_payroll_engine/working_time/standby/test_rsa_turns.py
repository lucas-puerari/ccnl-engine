"""RSA AIOP pronta disponibilità: art. 53 of 2012 and art. 58 of 2026.

12 hours pay 15.00 euro until 10 December 2026 (agreement of 22 October
2013) and 17.00 from 11 December; a shorter turn is paid pro rata, "maggiorata
del 10%" only under the CCNL of 10 December 2026.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("rsa-aiop")


@pytest.mark.parametrize(
    ("day", "rate"),
    [(date(2013, 10, 21), "12.00"), (date(2013, 10, 22), "15.00")],
)
def test_the_rate_of_2012_rises_on_22_october_2013(day: date, rate: str) -> None:
    """Art. 53 of 2012 paid 12.00; the agreement of 22 October 2013, 15.00."""
    work = load_ccnl("rsa-aiop").work_rules
    assert work is not None
    assert work.standby_rules is not None
    assert work.standby_rules.turn_rate is not None

    assert work.standby_rules.turn_rate.value_at(day) == Decimal(rate)
