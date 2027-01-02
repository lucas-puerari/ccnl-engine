"""School fixed allowances, 2025 Art. 14 p. 23 and 2027 Art. 6 p. 6.

Tables A3-A5 pp. 49-50 (2025) and pp. 16-17 (2027) set the
monthly RPD and CIA and the annual fixed DSGA allowance for twelve months.
"""

from __future__ import annotations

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def allowances(
    year: int, level: str, roles: frozenset[str] = frozenset()
) -> dict[str, Decimal]:
    """Return fixed allowance items of a full school payroll month.

    Returns:
        The monthly CIA, RPD and DSGA fixed direction amounts.
    """
    hired = date(year - 1, 9, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 31),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                level_code=level,
                category=(
                    WorkerCategory.QUADRO
                    if level == "FUNZIONARIO_ED_ESPERTO"
                    else WorkerCategory.OPERAIO
                    if level == "COLLABORATORE_SCOLASTICO"
                    else WorkerCategory.IMPIEGATO
                ),
                roles=roles,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return {
        code: sum(
            (
                item.amount
                for item in result.pay_items
                if item.item_id.startswith(f"allowance_{code}_")
            ),
            Decimal(0),
        )
        for code in ("CIA", "RPD_0", "DSGA_FIXED")
    }


@pytest.mark.parametrize(
    ("year", "assistant", "teacher", "dsga"),
    [
        (2026, "97.80", "205.10", "252.66"),
        (2027, "104.20", "210.40", "269.08"),
    ],
)
def test_arts_fixed_allowances_all_school_components(
    year: int, assistant: str, teacher: str, dsga: str
) -> None:
    """A5 assistant CIA; A3 teacher 0-14 RPD; A4 DSGA 3031.90/12 or 3229/12.

    The 2025 table applies in the computed 2026 month; the 2025 and 2027
    tables give respectively CIA 97.80/104.20,
    RPD 205.10/210.40, and fixed direction 3031.90/3229.00 annually.
    """
    assert allowances(year, "ASSISTENTE")["CIA"] == Decimal(assistant)
    assert allowances(year, "DOCENTE_SECONDARIA")["RPD_0"] == Decimal(teacher)
    direction = allowances(year, "FUNZIONARIO_ED_ESPERTO", frozenset({"dsga"}))
    assert direction["DSGA_FIXED"].quantize(Decimal("0.01")) == Decimal(dsga)
    assert direction["CIA"] == Decimal(0)


def test_2024_ata_cia_increase_and_classification() -> None:
    """2022-24 A5 p. 52: 79.40 + 4.90 = 84.30; 87.50 + 5.40 = 92.90.

    CCNL 2019-21 art. 74(3-4), p. 92: functionary CIA begins with the
    new classification; 98.00 + 6.00 = 104.00 when in that area.
    """
    for level, day, expected in (
        ("COLLABORATORE_SCOLASTICO", date(2023, 12, 31), "79.40"),
        ("COLLABORATORE_SCOLASTICO", date(2024, 1, 1), "84.30"),
        ("OPERATORE", date(2024, 1, 1), "84.30"),
        ("ASSISTENTE", date(2024, 1, 1), "92.90"),
        ("FUNZIONARIO_ED_ESPERTO", date(2024, 4, 30), None),
        ("FUNZIONARIO_ED_ESPERTO", date(2024, 5, 1), "104.00"),
        ("FUNZIONARIO_ED_ESPERTO", date(2024, 12, 31), "104.00"),
        ("FUNZIONARIO_ED_ESPERTO", date(2025, 1, 1), "109.50"),
    ):
        got = historical_allowance(level, "CIA", day)
        assert got == (None if expected is None else Decimal(expected))


def historical_allowance(level: str, code: str, day: date) -> Decimal | None:
    """Read a historical contractual quota without unsupported tax tables.

    Returns:
        The monthly quota; None where the allowance is not applicable.
    """
    grid = load_ccnl("istruzione-ricerca-aran").level_by_code(level).fixed_allowances
    period = next(a for a in grid if a.code == code).monthly.period_at(day)
    assert period is not None
    return period.value


def test_telework_project_monthly_reimbursement_caller_amount() -> None:
    """2007 Art. 139 p. 115: the school project sets the utility refund.

    An approved project specifying EUR 40 for March is supplied by the
    caller; the national article does not specify a monetary tariff.
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        elements=(
            IndividualElement(
                code="telework_utility_project",
                monthly=Decimal("40.00"),
                extra_months=False,
            ),
        ),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if "telework_utility_project" in item.item_id
        ),
        Decimal(0),
    ) == Decimal("40.00")


def test_mobility_first_installation_caller_amount() -> None:
    """2007 Art. 10 pp. 17-18: integrative bargaining sets the flat amount.

    If the bargaining award is EUR 80, the caller provides EUR 80 for
    first installation; the national article does not set a euro rate.
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        BonusEvent(date(2026, 3, 10), Decimal("80.00")),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal("80.00")


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("COLLABORATORE_SCOLASTICO", "94.60"),
        ("ASSISTENTE", "104.20"),
        ("FUNZIONARIO_ED_ESPERTO", "116.60"),
    ],
)
def test_a5_2027_ata_cia(level: str, amount: str) -> None:
    """Table A5 p. 17: 94.60 collaborator, 104.20 assistant, 116.60 functionary."""
    assert allowances(2027, level)["CIA"] == Decimal(amount)
