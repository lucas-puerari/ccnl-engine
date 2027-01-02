"""Area Meccanica artigianato, Metalmeccanica: minimo, scatti, hours, apprentices.

- Signed renewal of 19 November 2024 (sha256 6f8424cb05c7), p. 27: the
  tabellare of 1 July 2025 (paid here in January 2026, the first year of the
  tax tables), 1 March 2026 and 1 November 2026.
- Scatti (EBNA 2026, artt. 57 and 64): every two years, at most five, 32.94,
  29.08, 26.13, 24.29, 21.72, 20.24 and 18.40 from level 1 to 6.  Hired on 1
  January 2020, three by March 2026.
- Art. 22 (EBNA 2021, sha256 f8cd3c425823, pp. 82-83), on the "retribuzione di
  fatto" over 173: overtime 25%, holiday 45%, overtime at night 55%; on the
  Saturday 25% for the first three hours, 50% after.  Level 4 in March 2026,
  1,656.98: 9.5779 an hour.
- Art. 26, accordo interconfederale 1 February 2018, points 2-6 (pp. 91-92): the
  first level is paid 45, 55, 60 and 70% by year, the third 70% and 80% by
  half of a programme past a year, 80% within it; training in the firm 10% of
  the pay due.  Level 3, 1,758.00, 93 hours of work, 20 of training and 60 of
  school, 173 in all: 1,758 / 173 x 95 = 965.38 at the whole rate.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_ID = "metalmeccanico-artigianato"
_LEVELS = ("1", "2", "2bis", "3", "4", "5", "6")
#: Year and month of each column of p. 27, and its amounts by level.
_MINIMI = {
    (2026, 1): "2049.51 1906.99 1800.66 1731.48 1631.98 1571.83 1498.88",
    (2026, 3): "2080.91 1936.20 1828.24 1758.00 1656.98 1595.91 1521.84",
    (2026, 11): "2106.03 1959.57 1850.31 1779.22 1676.98 1615.17 1540.21",
}


def _category(level: str) -> WorkerCategory:
    """Choose a worker category for the table case.

    Returns:
        Impiegato for 1 and operaio for the other ordinary levels.
    """
    return WorkerCategory.IMPIEGATO if level == "1" else WorkerCategory.OPERAIO


_HOURS = DualHours(school=Decimal(60), company_training=Decimal(20), work=Decimal(93))


@pytest.mark.parametrize(
    ("year", "month", "level", "amount"),
    [
        pytest.param(year, month, level, amount, id=f"{year}-{month:02d}-{level}")
        for (year, month), amounts in _MINIMI.items()
        for level, amount in zip(_LEVELS, amounts.split(), strict=True)
    ],
)
def test_the_minimo_of_each_tranche(
    year: int, month: int, level: str, amount: str
) -> None:
    """A worker with no scatto is paid the column of the month."""
    result = run(
        month,
        ccnl=_ID,
        level=level,
        year=year,
        hired=date(year, 1, 1),
        category=_category(level),
    )

    assert paid(result, f"base_salary_{year}-{month:02d}-regular") == Decimal(amount)


def test_the_july_2025_minimi_include_both_afac_tranches() -> None:
    """Renewal 2024 pp. 20, 24 and 27: AFAC became tabellare on 1 Dec 2024.

    January 2026 still uses the July 2025 column. For each level take the
    Nov 2023 minimum, both AFAC tranches and the Dec 2024 and July 2025 raises:

    1Q/1: 1,834.76 + 62.79 + 57.77 + 62.79 + 31.40 = 2,049.51.
    2:    1,707.17 + 58.43 + 53.75 + 58.43 + 29.21 = 1,906.99.
    2bis: 1,611.99 + 55.17 + 50.75 + 55.17 + 27.58 = 1,800.66.
    3:    1,550.06 + 53.05 + 48.80 + 53.05 + 26.52 = 1,731.48.
    4:    1,460.98 + 50.00 + 46.00 + 50.00 + 25.00 = 1,631.98.
    5:    1,407.13 + 48.16 + 44.30 + 48.16 + 24.08 = 1,571.83.
    6:    1,341.83 + 45.92 + 42.25 + 45.92 + 22.96 = 1,498.88.
    """
    levels = (("1Q", WorkerCategory.QUADRO), *((lv, _category(lv)) for lv in _LEVELS))
    for (level, category), tabellare in zip(
        levels,
        (
            "2049.51",
            "2049.51",
            "1906.99",
            "1800.66",
            "1731.48",
            "1631.98",
            "1571.83",
            "1498.88",
        ),
        strict=True,
    ):
        result = run(
            1, ccnl=_ID, level=level, hired=date(2026, 1, 1), category=category
        )
        assert paid(result, "base_salary_2026-01-regular") == Decimal(tabellare), level


@pytest.mark.parametrize(
    ("level", "minimo", "scatto"),
    [
        ("1", "2080.91", "32.94"),
        ("2", "1936.20", "29.08"),
        ("2bis", "1828.24", "26.13"),
        ("3", "1758.00", "24.29"),
        ("4", "1656.98", "21.72"),
        ("5", "1595.91", "20.24"),
        ("6", "1595.91", "20.24"),
    ],
    ids=["1", "2", "2bis", "3", "4", "5", "6-paid-as-5"],
)
def test_the_fixed_scatto_of_each_level(level: str, minimo: str, scatto: str) -> None:
    """Three scatti over the minimo of March 2026.

    An operaio of the sixth is paid as the fifth after 24 months, scatti too.
    """
    result = run(
        3, ccnl=_ID, level=level, hired=date(2020, 1, 1), category=_category(level)
    )

    assert result.period_gross == Decimal(minimo) + 3 * Decimal(scatto)


@pytest.mark.parametrize(
    ("kind", "hours", "amount"),
    [
        (OvertimeKind.WEEKDAY, 4, "47.89"),
        (OvertimeKind.NIGHT, 4, "59.38"),
        (OvertimeKind.HOLIDAY, 4, "55.55"),
        (OvertimeKind.SATURDAY, 5, "64.65"),
    ],
    ids=["ordinary-25", "night-55", "holiday-45", "saturday-25-50"],
)
def test_the_overtime_of_art_22(kind: OvertimeKind, hours: int, amount: str) -> None:
    """The hours at 9.5779 and the premium of their kind."""
    event = OvertimeEvent(date(2026, 3, 14), Decimal(hours), kind=kind)
    worked = run(3, event, ccnl=_ID, level="4", hired=date(2025, 1, 1))
    alone = run(3, ccnl=_ID, level="4", hired=date(2025, 1, 1))

    assert worked.period_gross - alone.period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("programme", "elapsed", "length", "amount"),
    [
        ("first", 0, None, "434.42"),
        ("first", 12, None, "530.96"),
        ("first", 24, None, "579.23"),
        ("first", 36, None, "675.76"),
        ("third", 3, 24, "675.76"),
        ("third", 13, 24, "772.30"),
        ("third", 3, 12, "772.30"),
    ],
    ids=[
        "first-year-1",
        "first-year-2",
        "first-year-3",
        "first-year-4",
        "third-first-half",
        "third-second-half",
        "third-within-a-year",
    ],
)
def test_the_apprentice_of_the_first_and_third_level(
    programme: str, elapsed: int, length: int | None, amount: str
) -> None:
    """The share of the level, for the hours of work and of training."""
    kind = {
        "first": ApprenticeshipProgramme.FIRST_LEVEL,
        "third": ApprenticeshipProgramme.THIRD_LEVEL,
    }[programme]
    apprentice = Apprentice(
        elapsed, programme=kind, programme_months=length, hours=_HOURS
    )
    result = run(
        6,
        ccnl=_ID,
        level="3",
        apprentice=apprentice,
        roles=frozenset(),
        hired=date(2026, 1, 1),
    )

    assert paid(result, "base_salary_2026-06-regular") == Decimal(amount)
