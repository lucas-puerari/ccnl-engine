"""School salaries: 2027 agreement Art. 4 p. 4 and Table A2 pp. 15-16.

The table is annual pay for twelve months plus a thirteenth. Individual
amounts are above that minimum, not additions to the national table.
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
    FixedTerm,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def salary(
    level: str,
    year: int,
    hired: date,
    category: WorkerCategory,
    *,
    fixed_term: bool = False,
    elements: tuple[IndividualElement, ...] = (),
) -> tuple[Decimal, Decimal]:
    """Compute monthly tabellare plus seniority and caller's local amount.

    Returns:
        The national salary and the separately agreed local amount.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 31),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code=level,
                category=category,
                roles=frozenset(),
                contract_type=FixedTerm(renewals=0) if fixed_term else Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    base = sum(
        (
            p.amount
            for p in result.pay_items
            if p.item_id.startswith(("base_salary", "seniority"))
        ),
        Decimal(0),
    )
    local = sum(
        (p.amount for p in result.pay_items if "local_salary" in p.item_id),
        Decimal(0),
    )
    return base, local


@pytest.mark.parametrize(
    ("level", "category", "year", "annual"),
    [
        ("COLLABORATORE_SCOLASTICO", WorkerCategory.OPERAIO, 2026, "18175.08"),
        ("COLLABORATORE_SCOLASTICO", WorkerCategory.OPERAIO, 2027, "18485.88"),
        ("ASSISTENTE", WorkerCategory.IMPIEGATO, 2026, "20260.00"),
        ("ASSISTENTE", WorkerCategory.IMPIEGATO, 2027, "20606.44"),
        ("FUNZIONARIO_ED_ESPERTO", WorkerCategory.QUADRO, 2027, "26991.13"),
        ("DOCENTE_SECONDARIA", WorkerCategory.IMPIEGATO, 2026, "25267.04"),
    ],
)
def test_school_table_a2_zero_to_eight_years(
    level: str, category: WorkerCategory, year: int, annual: str
) -> None:
    """Table A2 pp. 15-16: the listed annual figure divided by twelve."""
    base, _ = salary(level, year, date(year - 1, 9, 1), category)
    assert base == (Decimal(annual) / 12).quantize(Decimal("0.01"))


def test_assistant_dated_salary() -> None:
    """Table A2 p. 15: assistant 2026 20,260 / 12; 2027 20,606.44 / 12."""
    for year, monthly in ((2026, "1688.33"), (2027, "1717.20")):
        base, _ = salary(
            "ASSISTENTE", year, date(year - 1, 9, 1), WorkerCategory.IMPIEGATO
        )
        assert base == Decimal(monthly)


def test_assistant_nine_to_fourteen_years() -> None:
    """Table A2 p. 15: 2026 assistant 9-14 EUR 22,243.12 / 12 = 1,853.59."""
    base, _ = salary("ASSISTENTE", 2026, date(2016, 1, 1), WorkerCategory.IMPIEGATO)
    assert base == Decimal("1853.59")


def test_2007_salary_structure_with_individual_element() -> None:
    """Art. 77 c. 1 p. 71: tabellare plus an agreed ad-personam amount.

    2026 A2 p. 15 assistant EUR 20,260 / 12 = 1,688.33; the
    separately agreed monthly EUR 40 brings the total to EUR 1,728.33.
    """
    base, personal = salary(
        "ASSISTENTE",
        2026,
        date(2026, 1, 1),
        WorkerCategory.IMPIEGATO,
        elements=(IndividualElement(code="local_salary", monthly=Decimal("40.00")),),
    )
    assert base == Decimal("1688.33")
    assert personal == Decimal("40.00")
    assert base + personal == Decimal("1728.33")


def test_remote_work_preserves_school_salary() -> None:
    """Art. 11 c. 4 p. 21 (2024): remote service keeps the same remuneration."""
    base, _ = salary("ASSISTENTE", 2026, date(2026, 1, 1), WorkerCategory.IMPIEGATO)
    assert base == Decimal("1688.33")  # Table A2 p. 15: 20,260 / 12.


def test_resident_overseas_local_salary_above_metropolitan_minimum() -> None:
    """Art. 106 c. 2 p. 95 (2007): higher local salary chosen by employer.

    For a 2026 secondary teacher, metropolitan EUR 25,267.04 / 12
    rounds to EUR 2,105.59. Local monthly EUR 2,225.59 is EUR 120 more.
    """
    base, local = salary(
        "DOCENTE_SECONDARIA",
        2026,
        date(2026, 1, 1),
        WorkerCategory.IMPIEGATO,
        fixed_term=True,
        elements=(
            IndividualElement(
                code="local_salary", monthly=Decimal("120.00"), extra_months=False
            ),
        ),
    )
    assert base == Decimal("2105.59")
    assert local == Decimal("120.00")
    assert base + local == Decimal("2225.59")
