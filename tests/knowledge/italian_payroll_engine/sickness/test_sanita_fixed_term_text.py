"""Sanità 2022-2024, Art. 51 c. 1 b-c (PDF p. 74)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("sanita-aran")


@pytest.mark.parametrize(
    ("hire", "expiry", "payable", "integration"),
    [
        (date(2026, 1, 1), date(2026, 3, 31), 90, "1176.48"),
        (date(2026, 1, 1), date(2026, 3, 31), 59, "797.62"),
        (date(2025, 12, 21), date(2026, 3, 20), 90, "910.61"),
    ],
    ids=["scaled-bands", "two-months", "term-end"],
)
def test_fixed_term_sick_pay(
    hire: date, expiry: date, payable: int, integration: str
) -> None:
    """The daily quota is (1,701.59 + 17.02 + 9.55) / 26; Sundays count only.

    Jan 16 to Feb 28 consumes 44 days. March 1 is Sunday. March 2-16 has
    13 paid days at 90%; March 17-30 has 12 at 50%, or 4 before expiry.
    With 59 payable days (two calendar months), March 1-15 has 12 full
    days: round each component to get 785.35 + 7.86 + 4.41 = 797.62.
    """
    result = commercio_run(
        SicknessEpisode(
            "sick", date(2026, 1, 16), date(2026, 3, 30), prior_worked_days=payable
        ),
        ccnl_id="sanita-aran",
        level_code="SUPPORTO",
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(term_ends_on=expiry),
        employment_period=EmploymentPeriod(hire),
        roles=frozenset(),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.endswith("_evt0_intg")
        ),
        Decimal(0),
    ) == Decimal(integration)


def test_the_seventh_month_of_a_long_fixed_term_is_paid() -> None:
    """Declared reading: 18 months is the limit of Art. 40, no 180 days are named.

    D.L. 463/1983 art. 5 c. 1 limits the pay to the days worked in the twelve
    months before: 273 from 1 January to 30 September 2025. April 2026 holds
    the days 183 to 212 of an illness of 1 October, in the nine months at 100%:
    a nurse hired for two years keeps the whole 2,298.21, not zero.
    """
    result = commercio_run(
        SicknessEpisode(
            "sick", date(2025, 10, 1), date(2026, 4, 30), prior_worked_days=273
        ),
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(term_ends_on=date(2026, 12, 31)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        roles=frozenset({"infermiere"}),
        month=4,
    )
    kept = gross_before_public_tfr(result) - paid(result, "_abs")
    assert kept == Decimal("2298.21")
