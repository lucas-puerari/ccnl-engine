"""Farmacie, urban and rural: Tabella B and the notice of arts. 69, 73 and 75.

CCNL of 7 September 2021.  Tabella B (PDF p. 58): the paga base of the rural
subsidised pharmacies.  Art. 73 (p. 27): 90 calendar days for the Quadri and
level 1, 60 for level 2, 45 for 3 and 4, 15 for 5 and 6.  Art. 69 (p. 27): a
firm that gives no notice pays the pay of the period "comprensiva dei ratei
di 13a e 14a mensilità"; art. 75 (p. 28): a worker who gives none loses "la
retribuzione di fatto", without them.  Art. 54 (p. 24) pays the EDR of 10.33
in 13 monthly payments, so not in the 14th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

_URBAN = "farmacie-private-h121"
_RURAL = "farmacie-rurali-sussidiate-h121"


@pytest.mark.census("farmacie-rurali-sussidiate-h121")
@pytest.mark.parametrize(
    ("level", "base"),
    [("Q1", "1602.21"), ("1", "1372.02"), ("6", "775.49")],
    ids=["q1", "first", "sixth"],
)
def test_the_rural_paga_base_of_tabella_b(level: str, base: str) -> None:
    """The payslip of October 2026."""
    result = regular_period(ccnl_id=_RURAL, level_code=level, month=10)

    assert amounts(result, "base_salary") == [Decimal(base)]


def _notice(ccnl: str, level: str, cause: TerminationCause) -> tuple[str, Decimal]:
    leaver = Leaver(ccnl, level, date(2025, 3, 1))
    result = terminate(leaver, date(2026, 10, 16), cause)
    (owed,) = (d for d in result.decisions if "unworked_days" in d.inputs)
    assert owed.amount is not None
    return str(owed.inputs["unworked_days"]), owed.amount


@pytest.mark.census("farmacie-private-h121")
@pytest.mark.parametrize(
    ("level", "days", "withheld"),
    [
        ("Q1", "90", "7036.11"),
        ("Q2", "90", "6419.91"),
        ("Q3", "90", "6209.91"),
        ("1", "90", "5909.91"),
        ("2", "60", "3495.76"),
        ("3", "45", "2489.25"),
        ("4", "45", "2314.13"),
        ("5", "15", "710.69"),
        ("6", "15", "663.63"),
    ],
)
def test_the_days_and_the_month_of_a_resignation(
    level: str, days: str, withheld: str
) -> None:
    """The month of October over 30 by the days: 1: 1,969.97 x 90 / 30."""
    paid = _notice(_URBAN, level, TerminationCause.RESIGNATION)

    assert paid == (days, Decimal(withheld))


@pytest.mark.parametrize(
    ("ccnl", "amount"),
    [
        pytest.param(
            _URBAN, "6892.31", marks=pytest.mark.census("farmacie-private-h121")
        ),
        pytest.param(
            _RURAL,
            "6692.22",
            marks=pytest.mark.census("farmacie-rurali-sussidiate-h121"),
        ),
    ],
    ids=["urban", "rural"],
)
def test_the_indemnity_of_the_firm_holds_the_ratei(ccnl: str, amount: str) -> None:
    """Level 1, 90 days: three months of M + M/12 + (M - 10.33)/12."""
    paid = _notice(ccnl, "1", TerminationCause.DISMISSAL)

    assert paid == ("90", Decimal(amount))
