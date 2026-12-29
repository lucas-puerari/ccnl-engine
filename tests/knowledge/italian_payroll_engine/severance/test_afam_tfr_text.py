"""AFAM salary at cessation enters TFR without another severance grant.

Tables D2 (2025-2027, pp. 32-33), arts. 16-17 (p. 11), and
2022-2024 art. 31 (p. 43). For an Assistant at the initial position,
the annual tabellare in 2026 is EUR 20,382.19 (1,698.52 a month)
and in 2027 EUR 20,754.67 (1,729.56 a month).
Tables D6 (2022-2024 p. 65; 2025-2027 p. 35) give CIA 126.98
and 135.28.

The thirteenth rateo is 1,698.52 / 12 = 141.54 and then
1,729.56 / 12 = 144.13. The TFR monthly bases are:

- 1,698.52 + 126.98 + 141.54 = 1,967.04;
- 1,729.56 + 135.28 + 144.13 = 2,008.97.

These are TFR wages, not a second severance grant.
"""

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
    TerminationCause,
    WorkerCategory,
)

pytestmark = pytest.mark.census("afam-aran")


def _cessation(year: int) -> tuple[Decimal, Decimal]:
    start = date(year, 1, 1)
    last = date(year, 1, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 1),
            payment_date=last,
            employment=Employment(
                ccnl_id="afam-aran",
                level_code="ASSISTENTE",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    start, last, ended_by=TerminationCause.DISMISSAL, just_cause=False
                ),
                seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    base = decision.inputs["base"]
    assert isinstance(base, Decimal)
    tabellare = sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("base_salary_")),
        Decimal(0),
    )
    return base, tabellare


def test_cessation_uses_only_the_salary_matured_at_that_date() -> None:
    """The TFR base uses the wage already due at each cessation."""
    old_base, old_tabellare = _cessation(2026)
    new_base, new_tabellare = _cessation(2027)
    assert old_tabellare == Decimal("1698.52")
    assert new_tabellare == Decimal("1729.56")
    assert old_base == Decimal("1967.04")
    assert new_base == Decimal("2008.97")
