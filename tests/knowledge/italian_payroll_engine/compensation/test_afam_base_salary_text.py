"""AFAM Art. 16 and Table D2, signed 2025-2027 pp. 11, 29-30.

D2 states annual tabellare over twelve months plus a thirteenth. Each
expected monthly salary is the printed annual figure divided by twelve,
rounded to cents. Articles 162-163, 2019-2021 pp. 192-193, assign life
models to Assistenti and laboratory technicians to Funzionari. Article
149(3)(b), pp. 176-177, leaves accessory compensation criteria to the
institution; the example EUR 75 is a caller-provided local agreement fact.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _pay(
    year: int,
    level: str,
    years: int = 0,
    role: str | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    hired = date(year - years, 1, 1)
    worker = Employment(
        ccnl_id="afam-aran",
        level_code=level,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        roles=frozenset({role}) if role else frozenset(),
        individual_elements=elements,
    )
    return regular_period(year=year, month=3, employment=worker)


# Printed annual amounts, not engine outputs: first and final service bands.
@pytest.mark.parametrize(
    ("level", "annual_2026", "annual_2027", "last_2026", "last_2027"),
    [
        ("OPERATORE", "18285.99", "18620.19", "23601.35", "24032.63"),
        ("ASSISTENTE", "20382.19", "20754.67", "27254.89", "27753.01"),
        ("FUNZIONARIO", "23515.01", "23944.73", "31885.41", "32468.13"),
        ("ELEVATA_QUALIFICAZIONE", "26655.24", "27142.32", "44808.71", "45627.59"),
        ("DOCENTE_PRIMA_FASCIA", "30280.92", "30834.36", "45366.95", "46196.03"),
        ("RICERCATORE", "24241.62", "24667.74", "36311.96", "36950.48"),
    ],
)
@pytest.mark.parametrize("year", [2026, 2027])
@pytest.mark.parametrize("years", [0, 35])
def test_d2_first_and_last_bands(
    level: str,
    annual_2026: str,
    annual_2027: str,
    last_2026: str,
    last_2027: str,
    year: int,
    years: int,
) -> None:
    """D2 pp. 29-30: the year and service band select the printed amount."""
    annual = (
        (annual_2026, annual_2027)[year - 2026]
        if years == 0
        else (
            last_2026,
            last_2027,
        )[year - 2026]
    )
    expected = (Decimal(annual) / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    result = _pay(year, level, years)
    tabellare = sum(amounts(result, "base_salary") + amounts(result, "seniority"))
    assert tabellare == expected


# Remaining annual D2 amounts (pp. 29-30), by service band and year.
# The 2025 column is retained for comparison; only 2026+ tax years can run.
_MIDDLE: dict[str, tuple[tuple[str, str, str], ...]] = {
    "OPERATORE": (
        ("18249.51", "18634.35", "18974.91"),
        ("19448.46", "19858.62", "20221.62"),
        ("20569.76", "21003.56", "21387.44"),
        ("21672.96", "22130.04", "22534.56"),
        ("22519.81", "22994.65", "23415.01"),
    ),
    "ASSISTENTE": (
        ("20395.56", "20825.76", "21206.28"),
        ("21924.05", "22386.41", "22795.61"),
        ("23375.52", "23868.36", "24304.68"),
        ("24848.04", "25371.96", "25835.76"),
        ("25892.76", "26438.88", "26922.00"),
    ),
    "FUNZIONARIO": (
        ("23555.76", "24052.44", "24492.12"),
        ("25425.59", "25961.75", "26436.23"),
        ("27202.82", "27776.54", "28284.14"),
        ("28974.24", "29585.28", "30126.00"),
        ("30255.36", "30893.28", "31458.00"),
    ),
    "ELEVATA_QUALIFICAZIONE": (
        ("27669.62", "28253.06", "28769.42"),
        ("31386.52", "32048.32", "32634.16"),
        ("35081.94", "35821.74", "36476.46"),
        ("37896.79", "38695.87", "39403.15"),
        ("40900.41", "41762.97", "42526.29"),
    ),
    "DOCENTE_PRIMA_FASCIA": (
        ("30719.89", "31367.65", "31941.01"),
        ("33935.99", "34651.67", "35284.91"),
        ("37130.70", "37913.70", "38606.58"),
        ("39444.84", "40276.68", "41012.76"),
        ("41947.74", "42832.38", "43615.26"),
    ),
    "RICERCATORE": (
        ("24538.16", "25064.96", "25506.44"),
        ("27047.22", "27629.10", "28116.78"),
        ("30016.34", "30653.06", "31186.70"),
        ("31545.78", "32222.22", "32789.10"),
        ("33548.58", "34267.98", "34870.86"),
    ),
}


@pytest.mark.parametrize("level", _MIDDLE)
@pytest.mark.parametrize("year", [2026, 2027])
@pytest.mark.parametrize("band", range(5))
def test_d2_intermediate_bands(level: str, year: int, band: int) -> None:
    """D2: the five intermediate bands each retain their annual tabellare."""
    annual = _MIDDLE[level][band][year - 2025]
    expected = (Decimal(annual) / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    result = _pay(year, level, (3, 9, 15, 21, 28)[band])
    tabellare = sum(amounts(result, "base_salary") + amounts(result, "seniority"))
    assert tabellare == expected


@pytest.mark.parametrize(
    ("role", "level", "annual"),
    [
        ("modello_vivente", "ASSISTENTE", "20382.19"),
        ("tecnico_laboratorio", "FUNZIONARIO", "23515.01"),
    ],
)
def test_specialists_receive_the_corresponding_staff_salary(
    role: str, level: str, annual: str
) -> None:
    """Arts. 162-163 pp. 192-193: ordinary area pay applies to specialists."""
    expected = (Decimal(annual) / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert amounts(_pay(2026, level, role=role), "base_salary") == [expected]


def test_institutional_accessory_compensation_is_a_caller_fact() -> None:
    """Art. 149(3)(b), pp. 176-177: a locally fixed EUR 75 enters monthly pay."""
    element = IndividualElement("afam_local_accessory", Decimal(75), extra_months=False)
    ordinary = _pay(2026, "ASSISTENTE")
    local = _pay(2026, "ASSISTENTE", elements=(element,))
    assert gross_before_public_tfr(local) - gross_before_public_tfr(
        ordinary
    ) == Decimal(75)
