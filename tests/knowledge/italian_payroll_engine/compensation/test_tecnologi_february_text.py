"""Sequence art. 1(3), table A: hire on the first table day."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("universita-tecnologi-aran")


@pytest.mark.parametrize(
    ("service_year", "monthly", "share"),
    [
        (2026, "2750.00", "550.00"),
        (2019, "3078.33", "615.67"),
        (2013, "3406.67", "681.33"),
        (2007, "3735.00", "747.00"),
        (2001, "4063.33", "812.67"),
        (1994, "4391.67", "878.33"),
    ],
)
def test_hire_on_first_table_day(service_year: int, monthly: str, share: str) -> None:
    """Table A PDF p. 9: 33,000/12 = 2,750; each band adds 3,940/12.

    Art. 1(3) PDF p. 4 puts table A in force on 25 February 2026.
    The engine's by_30 share for 25 February through month end is six
    thirtieths. Recognised service is an explicit caller fact; 6, 12,
    18, 24 and 31 years were completed before the preceding December.
    """
    result = regular_period(
        year=2026,
        month=2,
        employment=Employment(
            ccnl_id="universita-tecnologi-aran",
            level_code="TECNOLOGO",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 2, 25)),
            seniority=SeniorityFact.since(
                date(service_year, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
        ),
    )
    assert (Decimal(monthly) * Decimal(6) / 30).quantize(Decimal("0.01")) == Decimal(
        share
    )
    assert sum(
        (
            i.amount
            for i in result.pay_items
            if i.kind in {"base_salary_earning", "seniority_earning"}
        ),
        Decimal(0),
    ) == Decimal(share)


def test_february_28_leaver_receives_accrued_salary() -> None:
    """Table A p. 9: 2,750 x (30 - 25 + 1)/30 = EUR 550.00.

    Leaving on February 28 finishes the commercial 30-day February;
    it does not create an additional full month's salary.
    """
    result = regular_period(
        year=2026,
        month=2,
        employment=Employment(
            ccnl_id="universita-tecnologi-aran",
            level_code="TECNOLOGO",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                date(2026, 2, 25), date(2026, 2, 28), TerminationCause.RESIGNATION
            ),
            seniority=SeniorityFact.since(
                date(2026, 2, 25), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
        ),
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("550.00")
    ]
