"""RSA AIOP art. 53: the position allowance by years in the same level.

"al compimento del 5° anno di anzianità nella medesima azienda ed al
medesimo livello [...] 40,00 euro"; 20.00 more at 10 years and at 20, from
11 December 2026.  Art. 48 of 2012 already paid the 40.00 at 5 years.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("rsa-aiop")


def _run(level_since: date | None, *, year: int = 2027) -> PeriodResult:
    hired = date(2004, 1, 1)
    return regular_period(
        employment=Employment(
            ccnl_id="rsa-aiop",
            level_code="C",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(started_on=hired),
            pension_fund=NoPensionFund(),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            level_started_on=level_since,
        ),
        year=year,
    )


def _position(result: PeriodResult) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if "IND_POSIZIONE" in item.item_id),
        Decimal("0.00"),
    )


@pytest.mark.parametrize(
    ("level_since", "amount"),
    [
        (date(2023, 1, 1), "0.00"),  # 4 years
        (date(2021, 1, 1), "40.00"),  # 6 years
        (date(2016, 1, 1), "60.00"),  # 11 years
        (date(2006, 1, 1), "80.00"),  # 21 years
    ],
)
def test_the_steps_at_5_10_and_20_years_in_the_level(
    level_since: date, amount: str
) -> None:
    """In January 2027: 40, then 60, then 80 euro a month."""
    assert _position(_run(level_since)) == Decimal(amount)


def test_before_the_renewal_only_the_step_at_5_years() -> None:
    """Art. 48 of 2012: 40 euro in January 2026 even after 21 years."""
    assert _position(_run(date(2005, 1, 1), year=2026)) == Decimal("40.00")


def test_an_unknown_level_date_is_asked() -> None:
    """Hired 23 years ago: the date in the level decides the allowance."""
    result = _run(None)

    assert _position(result) == Decimal("0.00")
    assert any(i.code == "level_service_unknown" for i in result.issues)
