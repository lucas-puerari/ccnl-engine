"""AIOP-ARIS Art. 63, pp. 93-94: the table enumerates the covered grades."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    ("grade", "salary", "specific"),
    [
        ("D", "1953.87", "35.72"),
        ("D1", "2022.94", "0.00"),
        ("D2", "2084.77", "0.00"),
        ("D3", "2147.12", "0.00"),
        ("D4", "2209.98", "0.00"),
        ("DS", "2101.08", "35.72"),
        ("DS1", "2180.26", "35.72"),
        ("DS2", "2261.56", "35.72"),
        ("DS3", "2345.38", "0.00"),
    ],
)
def test_only_named_grades_receive_the_annual_428_66(
    grade: str, salary: str, specific: str
) -> None:
    """The printed 428.66 / 12 rounds to 35.72; unlisted grades get none."""
    role = "specific_ds_care_lead" if grade.startswith("DS") else "specific_d_care"
    result = commercio_run(
        ccnl_id="sanita-privata-aiop-aris", level_code=grade, roles=frozenset({role})
    )
    assert result.period_gross == Decimal(salary) + Decimal(specific)


@pytest.mark.parametrize(
    ("months", "salary", "specific"),
    [
        (239, "2101.08", "35.72"),
        (240, "2180.26", "35.72"),
        (300, "2261.56", "35.72"),
        (360, "2345.38", "0.00"),
    ],
    ids=["DS", "DS1", "DS2", "DS3"],
)
def test_nursing_coordinator_keeps_only_the_printed_ds_allowance(
    months: int, salary: str, specific: str
) -> None:
    """The existing nurse and coordinator facts are sufficient, without double pay."""
    credit = SeniorityFact(
        400, date(2026, 2, 28), SenioritySource.EMPLOYER_RECORDS, career_months=months
    )
    for care in (
        set(),
        {"specific_d_care"},
        {"specific_d_care", "specific_ds_care_lead"},
    ):
        result = commercio_run(
            ccnl_id="sanita-privata-aiop-aris",
            level_code="D",
            roles=frozenset({"career_assigned_clinical_coordinator", *care}),
            seniority=credit,
        )
        assert result.period_gross == Decimal(salary) + (
            Decimal(specific) if care else 0
        )
