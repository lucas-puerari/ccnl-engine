"""School tabellare from the signed 2025-2027 tables and 2007 part-time clause."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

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

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _base(level: str, year: int, hired: date, *, half_time: bool = False) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 31),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code=level,
                category=(
                    WorkerCategory.OPERAIO
                    if level in {"COLLABORATORE_SCOLASTICO", "OPERATORE"}
                    else WorkerCategory.QUADRO
                    if level == "FUNZIONARIO_ED_ESPERTO"
                    else WorkerCategory.IMPIEGATO
                ),
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(18 if half_time else 36)),
                full_time_weekly_hours=WeeklyHours(Decimal(36)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return sum(
        (
            p.amount
            for p in result.pay_items
            if p.item_id.startswith(("base_salary", "seniority"))
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "year", "annual"),
    [
        ("COLLABORATORE_SCOLASTICO", 2026, "18175.08"),
        ("COLLABORATORE_SCOLASTICO", 2027, "18485.88"),
        ("OPERATORE", 2026, "18615.77"),
        ("OPERATORE", 2027, "19384.86"),
        ("FUNZIONARIO_ED_ESPERTO", 2026, "26537.29"),
        ("FUNZIONARIO_ED_ESPERTO", 2027, "26991.13"),
        ("ASSISTENTE", 2026, "20260.00"),
        ("DOCENTE_LAUREATO_SECONDARIA_II", 2027, "25699.16"),
    ],
)
def test_current_a2_first_fascia(level: str, year: int, annual: str) -> None:
    """Table A2 pp. 15-16: annual tabellare / 12 for each dated profile."""
    assert _base(level, year, date(year - 1, 9, 1)) == (Decimal(annual) / 12).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def test_a1_increase_is_embedded_in_a2_fascia() -> None:
    """A1 pp. 13-14 and A2 pp. 15-16: no second payment of the increment.

    Assistant 0-8 annual tabellare 2026 EUR 20,260 and 2027 EUR 20,606.44;
    their monthly difference is EUR 28.87 (rounded monthly grid values).
    Teacher graduate 9-14: 2026 EUR 28,866.69 / 12 = EUR 2,405.56;
    2027 EUR 29,360.37 / 12 = EUR 2,446.70. Difference EUR 41.14
    is the A1 change from EUR 95.09 to EUR 136.23.
    """
    assistant_2026 = _base("ASSISTENTE", 2026, date(2025, 9, 1))
    assistant_2027 = _base("ASSISTENTE", 2027, date(2026, 9, 1))
    assert assistant_2026 == Decimal("1688.33")
    assert assistant_2027 - assistant_2026 == Decimal("28.87")
    teacher_2026 = _base("DOCENTE_LAUREATO_SECONDARIA_II", 2026, date(2016, 1, 1))
    teacher_2027 = _base("DOCENTE_LAUREATO_SECONDARIA_II", 2027, date(2017, 1, 1))
    assert teacher_2026 == Decimal("2405.56")
    assert teacher_2027 == Decimal("2446.70")
    assert teacher_2027 - teacher_2026 == Decimal("41.14")


def test_school_part_time_tabellare() -> None:
    """2007 Art. 39(10) p. 45: half of A2 p. 15 EUR 20,260 / 12 is EUR 844.17."""
    assert _base("ASSISTENTE", 2026, date(2025, 9, 1), half_time=True) == Decimal(
        "844.17"
    )
