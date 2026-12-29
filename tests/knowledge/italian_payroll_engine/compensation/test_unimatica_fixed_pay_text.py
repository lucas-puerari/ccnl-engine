"""Informatica PMI (Unimatica): the fixed pay, the ferie and the flex benefits.

Renewal of 8 April 2025, corrected on 14 April 2025 (CNEL 216350, p. 12): the
minimi of each level from 1 January 2025, 2026 and 2027.  Contingenza of annex
24 and the EDR of 10.33 complete the month:

- level 5 in 2026: 1,529.38 + 525.47 + 10.33 = 2,065.18;
- quadro in 2026: 2,242.26 + 541.65 + 10.33 = 2,794.24.  The 51.65 of the
  "Norma transitoria per il settore grafico-editoriale" (art. 88) are only of
  the quadri of that sector "in forza al 16 marzo 1993";
- level 4 before the renewal is 1,518.13 in this table and in art. 108 of the
  printed edition of 2021, 1,518.10 in the text of 9 March 2021 (p. 14), in the
  table of 8 April 2025 (p. 8) and in annex 24.

Art. 69 (agreement of 9 July 2018, p. 80): 175 hours and 30 minutes of ferie a
year; "La giornata è pari ad un quinto dell'orario medio settimanale", 7.8 hours:
22.5 days, 175.5 / 169 of a month.
Art. 10 bis (renewal of 2025, p. 5): flex benefits of 258 "a partire dal mese
di febbraio di ogni singolo anno", 300 for 2025, 2026 and 2027, "superato il
periodo di prova, in forza al primo gennaio di ciascun anno o successivamente
assunti entro il 31 dicembre", "non riproporzionabili per i lavoratori part time".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

_ID = "informatica-pmi-unimatica"

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

#: Level: the minimo signed for 2025, 2026 and 2027, then the contingenza.
_TABLE = {
    "Q": ("2154.22", "2242.26", "2286.29", "541.65"),
    "1": ("2145.64", "2233.33", "2277.18", "539.99"),
    "2": ("1813.21", "1887.41", "1924.51", "533.19"),
    "3": ("1692.36", "1761.59", "1796.21", "530.40"),
    "4": ("1582.75", "1647.36", "1679.67", "528.03"),
    "5": ("1469.38", "1529.38", "1559.38", "525.47"),
    "6": ("1354.45", "1407.71", "1434.34", "523.01"),
    "7": ("1175.24", "1222.46", "1246.07", "519.63"),
    "8": ("1084.33", "1128.71", "1150.90", "517.35"),
    "9": ("988.83", "1029.31", "1049.54", "515.40"),
    "10": ("867.87", "903.38", "921.13", "512.87"),
}


@pytest.mark.parametrize("level", list(_TABLE))
def test_the_month_is_the_signed_minimo_the_contingenza_and_the_edr(
    level: str,
) -> None:
    """Three dates for each level, no allowance but that of the cash handlers."""
    *minimi, contingenza = map(Decimal, _TABLE[level])
    (found,) = (lv for lv in load_ccnl(_ID).levels if lv.code == level)

    assert [
        found.base_salary.value_at(date(year, 1, 1)) for year in (2025, 2026, 2027)
    ] == [minimo + contingenza + Decimal("10.33") for minimo in minimi]
    assert [a.code for a in found.fixed_allowances] == ["MANEGGIO_DENARO"]


#: Level: the minimo before the renewal, the signed increases of 2025 and 2026.
_INCREASES = {
    "Q": ("2066.17", "88.05", "88.05"),
    "1": ("2057.95", "87.69", "87.69"),
    "2": ("1739.01", "74.20", "74.20"),
    "3": ("1623.13", "69.23", "69.23"),
    "4": ("1518.13", "64.62", "64.62"),
    "5": ("1409.38", "60.00", "60.00"),
    "6": ("1301.20", "53.25", "53.25"),
    "7": ("1128.02", "47.22", "47.22"),
    "8": ("1039.95", "44.38", "44.38"),
    "9": ("948.36", "40.47", "40.47"),
    "10": ("832.37", "35.50", "35.50"),
}


@pytest.mark.parametrize("level", list(_INCREASES))
def test_the_month_before_the_renewal(level: str) -> None:
    """Column "minimi" of the same table; its increases lead to 2026 to the cent."""
    before, *increases = map(Decimal, _INCREASES[level])
    contingenza = Decimal(_TABLE[level][3])
    (found,) = (lv for lv in load_ccnl(_ID).levels if lv.code == level)
    december = found.base_salary.value_at(date(2024, 12, 31))
    total = found.base_salary.value_at(date(2026, 1, 1)) - december

    assert december == before + contingenza + Decimal("10.33")
    assert abs(total - sum(increases)) <= Decimal("0.02")


@pytest.mark.parametrize(
    ("month", "hired", "level", "scatti"),
    [
        pytest.param(9, date(2024, 9, 10), "5", None, id="the-month-of-the-two-years"),
        pytest.param(10, date(2024, 9, 10), "5", "13.43", id="the-month-after"),
        pytest.param(9, date(2020, 1, 1), "4", "41.82", id="three-of-level-4"),
        pytest.param(9, date(2010, 9, 10), "3", "72.30", id="no-more-than-five"),
        pytest.param(9, date(2010, 9, 10), "10", "58.10", id="five-of-level-10"),
    ],
)
def test_the_scatti(month: int, hired: date, level: str, scatti: str | None) -> None:
    """Art. 45: one for each two years, five at most, at the amount of the level."""
    result = run(
        month,
        ccnl=_ID,
        level=level,
        category=WorkerCategory.IMPIEGATO,
        hired=hired,
        week=(39, 39),
        roles=frozenset(),
    )

    found = [i.amount for i in result.pay_items if "seniority" in i.item_id]
    assert found == ([] if scatti is None else [Decimal(scatti)])


def test_a_quadro_has_no_allowance_of_the_graphic_sector() -> None:
    """2,794.24 in March 2026, not 2,845.89."""
    result = commercio_run(ccnl_id=_ID, level_code="Q", category=WorkerCategory.QUADRO)

    amounts = {i.item_id: i.amount for i in result.pay_items}
    assert amounts["base_salary_2026-03-regular"] == Decimal("2794.24")


@pytest.mark.parametrize(
    ("taken", "expected"),
    [
        pytest.param("0", "2186.45", id="whole-year"),
        pytest.param("5", "1700.57", id="a-week-taken"),
    ],
)
def test_the_ferie_left_at_the_end_of_the_year(taken: str, expected: str) -> None:
    """2,105.47 x 175.5 / 169, then less 39 hours for a week of five days."""
    before = LeaveBalance(
        LeaveBucket.FERIE, 2026, Decimal("22.5") * 11, 12 * Decimal(taken)
    )
    result = run(
        12,
        ccnl=_ID,
        level="5",
        category=WorkerCategory.IMPIEGATO,
        hired=date(2020, 1, 1),
        ended=date(2026, 12, 31),
        leave=(before,),
    )

    (paid,) = (i.amount for i in result.pay_items if "ferie" in i.item_id)
    assert paid == Decimal(expected)


@pytest.mark.parametrize(
    ("month", "worker", "expected"),
    [
        pytest.param(2, {}, "300.00", id="february"),
        pytest.param(3, {}, None, id="not-again-in-march"),
        pytest.param(
            2, {"weekly_hours": WeeklyHours(Decimal(20))}, "300.00", id="part-time"
        ),
        pytest.param(
            2,
            {
                "employment_period": EmploymentPeriod(
                    date(2026, 1, 12), probation_until=date(2026, 5, 12)
                )
            },
            None,
            id="in-probation",
        ),
        pytest.param(
            2,
            {
                "employment_period": EmploymentPeriod(
                    date(2026, 1, 12), probation_until=date(2026, 2, 10)
                )
            },
            "300.00",
            id="probation-ends-in-february",
        ),
        pytest.param(
            5,
            {
                "employment_period": EmploymentPeriod(
                    date(2026, 1, 12), probation_until=date(2026, 4, 30)
                )
            },
            "300.00",
            id="month-after-the-probation",
        ),
        pytest.param(
            5,
            {
                "employment_period": EmploymentPeriod(
                    date(2026, 1, 12), probation_until=date(2026, 5, 12)
                )
            },
            "300.00",
            id="month-the-probation-ends",
        ),
        pytest.param(
            6,
            {
                "employment_period": EmploymentPeriod(
                    date(2026, 1, 12), probation_until=date(2026, 5, 12)
                )
            },
            None,
            id="not-again-in-june",
        ),
        pytest.param(
            9,
            {"employment_period": EmploymentPeriod(date(2026, 9, 14))},
            "300.00",
            id="hired-in-september",
        ),
        pytest.param(
            10,
            {"employment_period": EmploymentPeriod(date(2026, 9, 14))},
            None,
            id="not-again-in-october",
        ),
        pytest.param(
            3,
            {
                "employment_period": EmploymentPeriod(
                    date(2025, 11, 3), probation_until=date(2026, 3, 2)
                )
            },
            "300.00",
            id="probation-of-the-year-before",
        ),
    ],
)
def test_the_flex_benefits_of_the_year(
    month: int, worker: dict[str, object], expected: str | None
) -> None:
    """300 whole in February, or in the month a later worker is entitled from.

    "Superato il periodo di prova, in forza al primo gennaio di ciascun anno o
    successivamente assunti entro il 31 dicembre".
    """
    result = commercio_run(
        month=month,
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.IMPIEGATO,
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
        **worker,  # type: ignore[arg-type]
    )

    amounts = {i.item_id: i.amount for i in result.pay_items}
    paid = amounts.get(f"flexible_benefits_2026-{month:02}-regular_welfare")
    assert paid == (None if expected is None else Decimal(expected))


@pytest.mark.parametrize(
    ("month", "period", "expected"),
    [
        pytest.param(
            1,
            EmploymentPeriod(date(2020, 1, 1), date(2026, 1, 20)),
            "300.00",
            id="gone",
        ),
        pytest.param(
            1,
            EmploymentPeriod(date(2026, 1, 7), date(2026, 1, 30)),
            "300.00",
            id="hired-and-gone",
        ),
        pytest.param(
            1,
            EmploymentPeriod(
                date(2025, 11, 3), date(2026, 1, 30), probation_until=date(2026, 1, 12)
            ),
            "300.00",
            id="probation-over-in-january",
        ),
        pytest.param(
            1,
            EmploymentPeriod(
                date(2025, 11, 3), date(2026, 1, 12), probation_until=date(2026, 1, 20)
            ),
            None,
            id="gone-in-probation",
        ),
        pytest.param(
            4,
            EmploymentPeriod(
                date(2026, 3, 2), date(2026, 4, 20), probation_until=date(2026, 4, 25)
            ),
            None,
            id="gone-in-probation-in-april",
        ),
        pytest.param(
            2,
            EmploymentPeriod(
                date(2025, 11, 3), date(2026, 2, 13), probation_until=date(2026, 2, 20)
            ),
            None,
            id="gone-in-probation-in-february",
        ),
        pytest.param(
            2,
            EmploymentPeriod(date(2020, 1, 1), date(2026, 2, 13)),
            "300.00",
            id="gone-in-february",
        ),
        pytest.param(
            3,
            EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 13)),
            None,
            id="gone-after",
        ),
        pytest.param(
            1,
            EmploymentPeriod(date(2020, 1, 1), date(2026, 2, 13)),
            None,
            id="not-in-january-before",
        ),
    ],
)
def test_the_flex_benefits_of_who_leaves(
    month: int, period: EmploymentPeriod, expected: str | None
) -> None:
    """300 whole at the end for who was "in forza al primo gennaio".

    "O successivamente assunti entro il 31 dicembre": who comes and goes in
    January too; February is when the firms make the sum available.
    """
    result = commercio_run(
        month=month,
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.IMPIEGATO,
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
        employment_period=period,
    )

    amounts = {i.item_id: i.amount for i in result.pay_items}
    paid = amounts.get(f"flexible_benefits_2026-{month:02}-regular_welfare")
    assert paid == (None if expected is None else Decimal(expected))
