"""Contractual boundaries for the first payment of a seniority increment."""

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
from italian_payroll_engine.pay_item.facade import BaseSalaryEarning, SeniorityEarning


def _line(
    slug: str,
    level: str,
    hired: date,
    year: int,
    month: int,
    kind: type[BaseSalaryEarning | SeniorityEarning] = SeniorityEarning,
    *,
    category: WorkerCategory | None = None,
    subsector: str | None = None,
    legacy: bool | None = None,
) -> Decimal:
    """Return the monthly line to compare with the contract's calculation.

    Returns:
        The amount of the selected earnings kind, or zero if none is paid.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=slug,
                level_code=level,
                contract_type=Permanent(),
                category=category,
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact(0, hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector=subsector,
                legacy_section_applicable=legacy,
            ),
        )
    )
    return sum(
        (item.amount for item in result.pay_items if isinstance(item, kind)),
        Decimal(0),
    )


def _scatti(slug: str, level: str, hired: date, year: int, month: int) -> Decimal:
    """Return the applicable increment for the ordinary schedule.

    Returns:
        The seniority line of the payslip.
    """
    return _line(slug, level, hired, year, month)


@pytest.mark.parametrize(("day", "march"), [(15, "33.10"), (16, "0")])
@pytest.mark.census("autorimesse-ic35")
def test_autorimesse_art_42(day: int, march: str) -> None:
    """A1: 16 days of March remain after the 15th, but only 15 after the 16th."""
    hired = date(2024, 3, day)
    assert _scatti("autorimesse-ic35", "A1", hired, 2026, 3) == Decimal(march)
    assert _scatti("autorimesse-ic35", "A1", hired, 2026, 4) == Decimal("33.10")


@pytest.mark.parametrize(("day", "march"), [(15, "24.17"), (16, "0")])
@pytest.mark.census("autostrade-trafori")
def test_autostrade_art_36(day: int, march: str) -> None:
    """D: a whole EUR 24.17 if more than 15 calendar days remain."""
    hired = date(2024, 3, day)
    assert _scatti("autostrade-trafori", "D", hired, 2026, 3) == Decimal(march)
    assert _scatti("autostrade-trafori", "D", hired, 2026, 4) == Decimal("24.17")


@pytest.mark.parametrize(
    ("hire_year", "day", "march", "april"),
    [
        (2024, 1, "26.60", "53.20"),
        (2024, 15, "26.60", "53.20"),
        (2024, 16, "0", "53.20"),
        (2022, 15, "79.80", "106.40"),
        (2022, 16, "53.20", "106.40"),
    ],
)
@pytest.mark.census("consorzi-agrari-assocap")
def test_consorzi_art_34(hire_year: int, day: int, march: str, april: str) -> None:
    """Level 1: EUR 53.20 per step; only the new step is halved in March."""
    hired = date(hire_year, 3, day)
    assert _scatti("consorzi-agrari-assocap", "1", hired, 2026, 3) == Decimal(march)
    assert _scatti("consorzi-agrari-assocap", "1", hired, 2026, 4) == Decimal(april)


@pytest.mark.parametrize(
    ("day", "march"), [(1, "3001.64"), (15, "3001.64"), (16, "2906.31")]
)
@pytest.mark.census("assicurazioni-ania")
def test_ania_art_119(day: int, march: str) -> None:
    """L7: class 2/B rises by EUR 95.33 (3001.64 - 2906.31) at 48 months."""
    hired = date(2022, 3, day)
    ania = "assicurazioni-ania"
    assert _line(ania, "L7", hired, 2026, 3, BaseSalaryEarning) == Decimal(march)
    assert _line(ania, "L7", hired, 2026, 4, BaseSalaryEarning) == Decimal("3001.64")
    assert _line(ania, "L7", hired, 2026, 3) == Decimal(0)  # included in class pay


@pytest.mark.parametrize(
    ("hire_year", "hire_day", "year", "month", "amount"),
    [
        (2022, 17, 2026, 12, "7.62"),
        (2022, 18, 2026, 12, "7.20"),
        (2022, 17, 2027, 1, "22.86"),
        (2022, 18, 2027, 1, "22.44"),
        (2024, 17, 2026, 12, "0"),
        (2024, 17, 2027, 1, "12.70"),
        (2024, 18, 2027, 1, "12.28"),
    ],
)
@pytest.mark.census("igiene-ambientale-utilitalia")
def test_igiene_art_30(
    hire_year: int,
    hire_day: int,
    year: int,
    month: int,
    amount: str,
) -> None:
    """D2: July counts if 15 calendar days were served; 18/36 or 17/36."""
    hired = date(hire_year, 7, hire_day)
    assert _scatti("igiene-ambientale-utilitalia", "D2", hired, year, month) == Decimal(
        amount
    )


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize(
    ("legacy", "year", "month", "amount"),
    [
        (True, 2026, 6, "7.62"),
        (True, 2026, 7, "22.86"),
        (True, 2026, 12, "22.86"),
        (True, 2027, 1, "22.86"),
        (False, 2027, 1, "25.40"),
        (False, 2026, 7, "10.16"),
        (None, 2026, 7, "10.16"),
    ],
)
def test_igiene_art_30_uses_the_employers_july_cycle(
    legacy: bool | None, year: int, month: int, amount: str
) -> None:
    """D2 at 15.24: 18/36 in July 2023, increasing to 54/36 in July 2026.

    The ordinary employers pay 24/36 from January 2024 and 60/36 from 2027.
    """
    assert _line(
        "igiene-ambientale-utilitalia",
        "D2",
        date(2022, 1, 1),
        year,
        month,
        legacy=legacy,
    ) == Decimal(amount)


@pytest.mark.parametrize(
    ("hire_year", "hire_day", "year", "month", "amount"),
    [
        (2025, 17, 2026, 1, "6.63"),
        (2025, 18, 2026, 1, "5.52"),
        (2025, 17, 2027, 1, "6.63"),
        (2023, 17, 2026, 1, "33.13"),
        (2026, 17, 2027, 12, "0"),
    ],
)
@pytest.mark.census("farmacie-municipalizzate-assofarm")
def test_assofarm_art_23(
    hire_year: int,
    hire_day: int,
    year: int,
    month: int,
    amount: str,
) -> None:
    """1Q: 6/24 x 26.50 = 6.63; 5/24 = 5.52; a completed cycle adds 26.50."""
    hired = date(hire_year, 7, hire_day)
    assert _scatti(
        "farmacie-municipalizzate-assofarm", "1Q", hired, year, month
    ) == Decimal(amount)


@pytest.mark.parametrize(
    "slug",
    [
        pytest.param(
            "alimentari-federalimentare",
            id="industria",
            marks=pytest.mark.census("alimentari-federalimentare"),
        ),
        pytest.param(
            "alimentaristi-cooperative-e016",
            id="cooperative",
            marks=pytest.mark.census("alimentaristi-cooperative-e016"),
        ),
    ],
)
@pytest.mark.parametrize(
    ("category", "day", "march"),
    [
        (WorkerCategory.IMPIEGATO, 31, "26.83"),
        (WorkerCategory.OPERAIO, 1, "26.83"),
        (WorkerCategory.OPERAIO, 15, "14.71"),
        (WorkerCategory.OPERAIO, 16, "13.85"),
        (WorkerCategory.OPERAIO, 31, "0.87"),
    ],
)
def test_only_sugar_uses_annex_decorrenza(
    slug: str,
    category: WorkerCategory,
    day: int,
    march: str,
) -> None:
    """Level 4: 26.83 for the clerks; from the anniversary day for workers."""
    hired = date(2024, 3, day)
    assert _line(
        slug, "4", hired, 2026, 3, category=category, subsector="saccarifero"
    ) == Decimal(march)
    assert _line(
        slug, "4", hired, 2026, 4, category=category, subsector="saccarifero"
    ) == Decimal("26.83")
    assert _line(slug, "4", hired, 2026, 3, category=category) == Decimal(
        "26.83" if day == 1 else "0"
    )


@pytest.mark.parametrize("day", [21, 22])
@pytest.mark.census("impianti-sportivi-sport")
def test_sport_has_no_new_step_on_either_side_of_grandfathering(day: int) -> None:
    """The 2024 text preserves personal balances, not the 2015 biennial ladder."""
    hired = date(2015, 12, day)
    assert _scatti("impianti-sportivi-sport", "IV", hired, 2026, 3) == Decimal(0)
