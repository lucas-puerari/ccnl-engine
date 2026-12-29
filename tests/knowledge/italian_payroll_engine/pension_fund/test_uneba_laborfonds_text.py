"""UNEBA: Laborfonds for the workers of Trentino-Alto Adige.

CCNL UNEBA 2023-2025, art. 79 (PDF pp. 83-84): "1,05% della retribuzione
mensile utile per il computo del TFR" of each side, only to the fund the
parties will choose; earlier agreements on a negotiated fund "sono fatti
salvi".  The note Laborfonds filed with COVIP on 30 October 2026 (p. 116) takes
the workers of this CCNL at the same rates, from the month after the enrolment,
and 5.16 EUR at the first contribution, half each.

Level 4S from March 2026: 1,542.86 x 1.05% = 16.20; the solidarity is 10% of the
part of the employer, 1.62.  Enrolled on 10 March: April adds 2.58 to each part,
18.78 and 1.88.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.pension_fund.builders import posted, shares

pytestmark = pytest.mark.census("uneba-uneba")


@pytest.mark.parametrize(
    ("month", "parts"),
    [
        (4, ("18.78", "18.78", "1.88")),
        (5, ("16.20", "16.20", "1.62")),
    ],
)
def test_a_member_of_laborfonds(month: int, parts: tuple[str, ...]) -> None:
    """The fee falls in April, the month of the first contribution."""
    result = commercio_run(
        month=month,
        ccnl_id="uneba-uneba",
        level_code="4S",
        employment_period=EmploymentPeriod(date(2024, 3, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset({"sanita_uneba"})
        ),
        pension_fund=PensionFundEnrolment(
            "LABORFONDS",
            Decimal("0.0105"),
            tfr_to_fund=True,
            enrolled_on=date(2026, 3, 10),
        ),
    )

    assert posted(result) == shares(*parts)
