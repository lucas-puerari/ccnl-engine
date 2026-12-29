"""Permanent technologists' own tabular increases, not university-area pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")


@pytest.mark.parametrize(
    (
        "years",
        "sequence",
        "increase_2026",
        "annual_2026",
        "increase_2027",
        "annual_2027",
    ),
    [
        (0, "33000.00", "128.15", "34537.80", "326.87", "36922.44"),
        (6, "36940.00", "143.45", "38661.40", "365.89", "41330.68"),
        (12, "40880.00", "158.75", "42785.00", "404.92", "45739.04"),
        (18, "44820.00", "174.05", "46908.60", "443.94", "50147.28"),
        (24, "48760.00", "189.35", "51032.20", "482.97", "54555.64"),
        (31, "52700.00", "204.65", "55155.80", "522.00", "58964.00"),
    ],
    ids=["0_a_5", "6_a_11", "12_a_17", "18_a_23", "24_a_30", "31_in_poi"],
)
def test_technologist_tables_b1_and_b2(
    years: int,
    sequence: str,
    increase_2026: str,
    annual_2026: str,
    increase_2027: str,
    annual_2027: str,
) -> None:
    """Sequence table A p. 9 plus 2025-2027 tables B1/B2 pp. 21-22.

    B1 is a cumulative monthly raise: table A / 12 + B1 = B2 / 12.
    For the first band 33,000 / 12 + 128.15 = 2,878.15 in March 2026;
    in January 2027 33,000 / 12 + 326.87 = 3,076.87.
    Each later position is the tabular base plus its successive differences.
    A higher band reached in 2025 is paid from January 2026 (Art. 6 c. 3).
    """
    hire = date(2026 - years - (years > 0), 1, 1)
    for year, month, increase, annual in (
        (2026, 3, increase_2026, annual_2026),
        (2027, 1, increase_2027, annual_2027),
    ):
        expected = (Decimal(sequence) / 12 + Decimal(increase)).quantize(
            Decimal("0.01")
        )
        assert expected == (Decimal(annual) / 12).quantize(Decimal("0.01"))
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(year, month),
                payment_date=date(year, month, 27),
                employment=Employment(
                    ccnl_id="universita-tecnologi-aran",
                    level_code="TECNOLOGO",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hire),
                    seniority=SeniorityFact.since(
                        hire, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(),
            )
        )
        tabular = sum(
            (
                item.amount
                for item in result.pay_items
                if item.kind in {"base_salary_earning", "seniority_earning"}
            ),
            Decimal(0),
        )
        assert tabular == expected
