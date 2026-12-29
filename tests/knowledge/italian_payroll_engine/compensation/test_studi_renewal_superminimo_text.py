"""Studi renewal of 4 December 2026, art. 141 bis c. 1, p. 16.

"Il TEM non può essere oggetto di compensazione, sostituzione o assorbimento
con altri istituti retributivi": the tranches from March 2027 do not reduce an
absorbable superminimo. Level 3: 1,706.37 to 1,726.37 in December 2026 (the
last tranche of 2024, EUR 20.00) and 1,796.72 in March 2027 (EUR 70.35).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.rules import monthly_on
from italian_payroll_engine.inputs import IndividualElement

_CCNL = "studi-professionali-confprofessioni"
pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


@pytest.mark.parametrize(
    ("as_of", "day", "paid"),
    [
        pytest.param(date(2026, 11, 1), date(2026, 11, 30), "100.00", id="before"),
        pytest.param(date(2026, 11, 1), date(2026, 12, 31), "80.00", id="old-tranche"),
        pytest.param(date(2026, 11, 1), date(2027, 3, 31), "80.00", id="new-tranche"),
        pytest.param(date(2026, 12, 3), date(2028, 11, 30), "100.00", id="eve"),
        pytest.param(date(2027, 1, 1), date(2028, 11, 30), "100.00", id="after"),
    ],
)
def test_the_new_tranches_leave_the_superminimo_whole(
    as_of: date, day: date, paid: str
) -> None:
    """The EUR 20.00 of December 2026 absorb, the EUR 70.35 of March 2027 do not."""
    ccnl = load_ccnl(_CCNL)
    element = IndividualElement(
        "superminimo", Decimal(100), absorbable=True, as_of=as_of
    )
    kept = ccnl.parameters.minimum_not_absorbed_from
    assert monthly_on(element, ccnl.level_by_code("3"), day, kept) == Decimal(paid)
