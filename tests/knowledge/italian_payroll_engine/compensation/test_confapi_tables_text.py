"""The tables of Unionmeccanica-Confapi, typed from the signed pages.

Minimi: verbale of 11 June 2024 (from 1 June 2024), accord of 24 July 2025
(from 1 June 2025, 1 September 2025 and 1 June 2026), renewal of 4 June 2026,
p. 5 (from 1 June 2027 and 1 June 2028).  Scatti: CCNL of 3 July 2017, p. 116.
Standby and travel: verbali of 11 June 2024, 19 June 2025 and 17 June 2026.
Quadri: CCNL of 2017, art. 98 (p. 182).  EDR: 10.33 (Protocollo of 31 July
1992).

The verbale of June 2024 prints 1,566.89 for the first category, which the
accord of July 2025 states again as 1,566.94: the verbale stands for its own
year.  For June 2025 the accord differs from the verbale by five cents on the
first category and by one on the 2nd, 4th, 5th and 9th: the accord, the later
of the two, stands.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    StandbyEvent,
    StandbyKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.services import bundled_repository
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_DAYS = tuple(
    date(year, month, 1)
    for year, month in (
        (2024, 6),
        (2025, 6),
        (2025, 9),
        (2026, 6),
        (2027, 6),
        (2028, 6),
    )
)
#: The runs that pay the third, fourth and fifth column of the minimi.
_PAID = {2: (2026, 1), 3: (2026, 6), 4: (2027, 6)}
_KINDS = (
    "WORKED_DAY",
    "REST_DAY",
    "HOLIDAY",
    "WEEK",
    "WEEK_HOLIDAY",
    "WEEK_HOLIDAY_REST_DAY",
)


def _category(level: str) -> WorkerCategory:
    if level in {"8", "9"}:
        return WorkerCategory.QUADRO
    return WorkerCategory.IMPIEGATO if level > "5" else WorkerCategory.OPERAIO


@pytest.mark.parametrize(
    ("level", "scatto", "minimi"),
    [
        pytest.param(
            "1", "18.49", "1566.89 1587.31 1603.45 1639.96 1672.82 1712.98", id="1"
        ),
        pytest.param(
            "2", "21.59", "1730.47 1752.97 1770.79 1811.11 1847.40 1891.75", id="2"
        ),
        pytest.param(
            "3", "25.05", "1920.00 1944.96 1964.74 2009.48 2049.75 2098.96", id="3"
        ),
        pytest.param(
            "4", "26.75", "2003.23 2029.27 2049.91 2096.58 2138.59 2189.93", id="4"
        ),
        pytest.param(
            "5", "29.64", "2145.87 2173.77 2195.87 2245.87 2290.87 2345.87", id="5"
        ),
        pytest.param(
            "6", "32.43", "2300.75 2330.66 2354.36 2407.97 2456.22 2515.19", id="6"
        ),
        pytest.param(
            "7", "36.41", "2468.33 2500.42 2525.84 2583.36 2635.12 2698.38", id="7"
        ),
        pytest.param(
            "8", "40.95", "2684.27 2719.17 2746.82 2809.37 2865.66 2934.46", id="8"
        ),
        pytest.param(
            "9", "45.96", "2985.18 3023.99 3054.74 3124.30 3186.90 3263.42", id="9"
        ),
    ],
)
def test_the_minimo_and_the_five_scatti(level: str, scatto: str, minimi: str) -> None:
    """Six dates of the table, and three runs over ten years of service.

    Five scatti are the most the clause counts.  The tax tables start in 2026:
    a run pays the last three columns up to 2027, the others are read in the
    table of the agreement.
    """
    table = (
        bundled_repository().load_ccnl("metalmeccanico-confapi").level_by_code(level)
    )
    printed = [Decimal(minimo) for minimo in minimi.split()]
    assert [table.base_salary.value_at(day) for day in _DAYS] == printed
    for column, (year, month) in _PAID.items():
        result = run(
            month,
            level=level,
            category=_category(level),
            year=year,
            hired=date(2009, 1, 1),
        )
        run_id = f"{year}-{month:02}-regular"
        assert paid(result, f"base_salary_{run_id}") == printed[column]
        assert paid(result, f"seniority_{run_id}") == Decimal(scatto) * 5
        assert paid(result, f"EDR_{run_id}") == Decimal("10.33")


@pytest.mark.parametrize(
    ("month", "level", "amounts"),
    [
        pytest.param(1, "3", "5.76 8.67 9.36 37.48 38.17 41.09", id="2025-3"),
        pytest.param(1, "5", "6.87 10.77 11.56 45.10 45.88 49.79", id="2025-5"),
        pytest.param(1, "6", "7.89 12.98 13.66 52.45 53.12 58.21", id="2025-6"),
        pytest.param(9, "1", "5.87 8.83 9.54 38.19 38.90 41.87", id="2026-1"),
        pytest.param(9, "3", "5.87 8.83 9.54 38.19 38.90 41.87", id="2026-3"),
        pytest.param(9, "4", "7.00 10.97 11.78 45.96 46.75 50.74", id="2026-4"),
        pytest.param(9, "5", "7.00 10.97 11.78 45.96 46.75 50.74", id="2026-5"),
        pytest.param(9, "6", "8.04 13.23 13.92 53.45 54.13 59.32", id="2026-6"),
    ],
)
def test_the_standby_table(month: int, level: str, amounts: str) -> None:
    """Three groups of levels, six measures: the table of June holds to May."""
    for kind, amount in zip(_KINDS, amounts.split(), strict=True):
        event = StandbyEvent(date(2026, month, 8), StandbyKind[kind], Decimal(1))
        result = run(month, event, level=level, category=_category(level))
        assert paid(result, "_evt0") == Decimal(amount), kind


@pytest.mark.parametrize(
    ("group", "amounts"),
    [
        pytest.param(0, "5.69 8.56 9.24 37.00 37.68 40.56", id="1-to-3"),
        pytest.param(1, "6.78 10.63 11.41 44.52 45.29 49.15", id="4-and-5"),
        pytest.param(2, "7.79 12.81 13.48 51.77 52.44 57.46", id="6-to-9"),
    ],
)
def test_the_standby_table_of_2024(group: int, amounts: str) -> None:
    """Verbale of 11 June 2024, p. 2: read from the table, no run has 2024."""
    work = bundled_repository().load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.standby_rules is not None
    rates = work.standby_rules.bands[group].rates
    for kind, amount in zip(_KINDS, amounts.split(), strict=True):
        found = getattr(rates, kind.lower()).value_at(date(2024, 6, 1))
        assert found == Decimal(amount), kind


def test_the_travel_table_of_2024() -> None:
    """Verbale of 11 June 2024, p. 2: 49.68, 12.90 and 24.83."""
    work = bundled_repository().load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.travel_allowance is not None
    quotas = work.travel_allowance.quotas
    assert quotas is not None
    for series, amount in (
        (quotas.whole, "49.68"),
        (quotas.meal, "12.90"),
        (quotas.overnight, "24.83"),
    ):
        assert series is not None
        assert series.value_at(date(2024, 6, 1)) == Decimal(amount)


def test_an_hour_and_a_call_of_the_standby() -> None:
    """P. 99: the hour is 1/16 of the first column, a call with work 5 euro.

    Level 5: 8 hours 7.00 / 16 x 8 = 3.50; a week with two calls 45.96 + 10.
    """
    day = date(2026, 9, 8)
    hours = StandbyEvent(day, StandbyKind.HOURS, Decimal(8))
    week = StandbyEvent(day, StandbyKind.WEEK, Decimal(1), 2)
    assert paid(run(9, hours), "_evt0") == Decimal("3.50")
    assert paid(run(9, week), "_evt0") == Decimal("55.96")


@pytest.mark.parametrize(
    ("month", "meal", "night", "whole"),
    [
        pytest.param(1, "13.00", "25.28", "50.32", id="2025"),
        pytest.param(9, "13.14", "25.95", "51.28", id="2026"),
    ],
)
def test_the_travel_table(month: int, meal: str, night: str, whole: str) -> None:
    """One meal, two meals, the night alone and the whole day."""
    for meals, overnight, amount in (
        (1, False, Decimal(meal)),
        (2, False, Decimal(meal) * 2),
        (0, True, Decimal(night)),
        (2, True, Decimal(whole)),
    ):
        event = TravelAllowanceEvent(
            date(2026, month, 8),
            1,
            outside_municipality=True,
            meals_lodging="none",
            meals=meals,
            overnight=overnight,
        )
        assert paid(run(month, event), "_evt0") == amount


@pytest.mark.parametrize(
    ("level", "role", "suffix", "amount"),
    [
        pytest.param("9", "quadro", "IND_FUNZIONE_QUADRO", "69.72", id="quadro-a"),
        pytest.param("8", "quadro", "IND_FUNZIONE_QUADRO", "49.06", id="quadro-b"),
        pytest.param(
            "8",
            "quadro_oreficeria",
            "IND_FUNZIONE_QUADRO_OREFICERIA",
            "32.75",
            id="quadro-b-goldsmith",
        ),
        pytest.param("8", None, "IND_FUNZIONE_QUADRO", "0", id="no-role"),
    ],
)
def test_the_quadri_allowance(
    level: str, role: str | None, suffix: str, amount: str
) -> None:
    """Art. 98: 'indennità di funzione' by month, for who is a quadro."""
    result = run(
        9,
        level=level,
        category=WorkerCategory.QUADRO if role else WorkerCategory.IMPIEGATO,
        roles=frozenset({role}) if role else frozenset(),
    )
    assert paid(result, f"{suffix}_2026-09-regular") == Decimal(amount)
