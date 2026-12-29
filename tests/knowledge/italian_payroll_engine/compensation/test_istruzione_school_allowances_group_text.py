"""School allowances from the signed 2025 and 2027 tables and 2024 clauses."""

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
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def _allowance(
    year: int, level: str, code: str, hired: date, *, dsga: bool = False
) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                category=(
                    WorkerCategory.QUADRO
                    if level == "FUNZIONARIO_ED_ESPERTO"
                    else WorkerCategory.IMPIEGATO
                ),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset({"dsga"}) if dsga else frozenset(),
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith(f"allowance_{code}_")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("year", "hired", "code", "expected"),
    [
        (2026, date(2025, 9, 1), "RPD_0", "205.10"),
        (2026, date(2010, 1, 1), "RPD_15", "252.10"),
        (2026, date(1997, 1, 1), "RPD_28", "320.30"),
        (2027, date(2026, 9, 1), "RPD_0", "210.40"),
        (2027, date(2011, 1, 1), "RPD_15", "258.70"),
        (2027, date(1998, 1, 1), "RPD_28", "328.60"),
    ],
)
def test_a3_rpd_all_seniority_bands(
    year: int, hired: date, code: str, expected: str
) -> None:
    """Tables A3 p. 50 (2025) and p. 17 (2027): three monthly RPD bands."""
    assert _allowance(year, "DOCENTE_SECONDARIA", code, hired) == Decimal(expected)


@pytest.mark.parametrize(
    ("year", "rpd", "cia", "direction"),
    [(2026, "205.10", "97.80", "252.66"), (2027, "210.40", "104.20", "269.08")],
)
def test_a3_a4_a5_school_components(
    year: int, rpd: str, cia: str, direction: str
) -> None:
    """Tables A3-A5 pp. 50-51/17: DSGA 3031.90/12 and 3229/12, CIA and RPD.

    The annual fixed direction allowance is divided over twelve months,
    rounded once on the payslip: 3031.90/12 = 252.66; 3229/12 = 269.08.
    """
    hired = date(year - 1, 9, 1)
    assert _allowance(year, "DOCENTE_SECONDARIA", "RPD_0", hired) == Decimal(rpd)
    assert _allowance(year, "ASSISTENTE", "CIA", hired) == Decimal(cia)
    assert _allowance(
        year, "FUNZIONARIO_ED_ESPERTO", "DSGA_FIXED", hired, dsga=True
    ).quantize(Decimal("0.01")) == Decimal(direction)
    assert _allowance(year, "FUNZIONARIO_ED_ESPERTO", "CIA", hired, dsga=True) == 0
    assert _allowance(year, "FUNZIONARIO_ED_ESPERTO", "DSGA_FIXED", hired) == 0


@pytest.mark.parametrize(
    ("level", "award"),
    [
        ("ASSISTENTE", "350.00"),
        ("COLLABORATORE_SCOLASTICO", "214.50"),
        ("DOCENTE_INFANZIA_PRIMARIA", "343.75"),
    ],
)
def test_local_fund_awards_are_paid_once(level: str, award: str) -> None:
    """Pay local-fund awards as caller-supplied events.

    Art. 77 p. 91: local hardship award 350-800 yearly; Art. 80 c. 4
    and E1.7 bis p. 256: Slovenian ATA 214.50, primary teacher 343.75
    yearly, provided no other bilingualism award exists for the same purpose.
    The school reports its local-fund award as one event in the payment month.
    """
    result = commercio_run(
        BonusEvent(date(2026, 3, 10), Decimal(award)),
        ccnl_id=_ID,
        level_code=level,
        category=(
            WorkerCategory.OPERAIO
            if level == "COLLABORATORE_SCOLASTICO"
            else WorkerCategory.IMPIEGATO
        ),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal(award)
