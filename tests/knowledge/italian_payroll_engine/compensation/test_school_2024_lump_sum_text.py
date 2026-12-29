"""School 2023-24 one-off, CCNL 2022-24 Art. 16 p. 24."""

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
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _half_time(role: str) -> Decimal:
    """Return the one-off of the caller-requested half-time run.

    Returns:
        The gross one-off amount in euros.
    """
    hired = date(2018, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code="ASSISTENTE",
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset({role}),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(18)),
                full_time_weekly_hours=WeeklyHours(Decimal(36)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("role", "amount"), [("teacher", "111.70"), ("other_staff", "270.70")]
)
def test_past_service_role_sets_amount_without_a_payment_month(
    role: str, amount: str
) -> None:
    """Art. 16 cc. 1-2 p. 24: EUR 111.70 or EUR 270.70 on caller-requested run."""
    requested = f"school_2023_24_{role}_eligible"
    result = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        roles=frozenset({requested}),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(amount)]


def test_half_time_and_unstated_past_service() -> None:
    """Art. 16 c. 3 p. 24: EUR 270.70 x 18/36 = EUR 135.35."""
    assert _half_time("school_2023_24_other_staff_eligible") == Decimal("135.35")
    unstated = march_run(
        "istruzione-ricerca-aran", "ASSISTENTE", WorkerCategory.IMPIEGATO, roles=None
    )
    assert "una_tantum_required_role_missing" in {
        issue.code for issue in unstated.issues
    }
    assert not [item for item in unstated.pay_items if item.item_id.endswith("_evt0")]
