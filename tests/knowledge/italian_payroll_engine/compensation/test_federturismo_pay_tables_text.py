"""Industria turistica: the pay of the travel firms and of the small ones.

Circular of Federturismo Confindustria of 16 January 2025, p. 2, on the renewal
of 21 December 2024 (p. 37: for "i soli dipendenti del comparto delle imprese
viaggi e turismo e congressi" 70 EUR in January 2025, 30 in September 2025, 30
in September 2026, 40 in June 2027, 30 in December 2027 at level C2).

- Travel firms, C2: 1.626,59, 1.656,59, 1.686,59, 1.726,59 and 1.756,59.
- Small hotels (art. 178), C2: 1.633,36, 1.663,21, 1.698,04 and 1.747,79.
- Small agencies, text of 2016, art. 203, PDF p. 176: "sono ridotti delle
  seguenti misure", C2 13,43: 1,656.59 - 13.43 = 1,643.16 and 1,673.16.
- Small campsites, art. 341, p. 255: "verrà ridotta dei seguenti importi", C2
  6,71: 1,706.59 - 6.71 = 1,699.88.
- Increments of the travel firms, art. 206, p. 177: D2 30,99 and C2 33,06; the
  general ones of art. 114, p. 122, are 30,47 and 33,05.

Ten hours in September 2026 over 172: travel firms at 30% 127.47 and at night,
50% by art. 193, 147.09; small agencies 126.46 and 145.92; small hotels 128.34
and, at 60%, 157.96.  A diaria of the travel firms is of the small agencies too.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_CCNL = "industria-turistica-federturismo"
_LEVELS = {level.code: level for level in load_ccnl(_CCNL).levels}
_HOTEL_FIRST = {
    "A1": "2323.27",
    "A2": "2151.62",
    "B1": "2004.24",
    "B2": "1833.21",
    "C1": "1729.93",
    "C2": "1633.36",
    "C3": "1532.42",
    "D1": "1474.08",
    "D2": "1362.36",
}
_AGENCY_CUT = {
    "B1": "17.05",
    "B2": "16.01",
    "C1": "14.46",
    "C2": "13.43",
    "C3": "12.40",
    "D1": "12.14",
    "D2": "10.85",
}
_CAMPSITE_CUT = {
    "A1": "11.36",
    "A2": "10.33",
    "B1": "10.33",
    "B2": "8.78",
    "C1": "7.75",
    "C2": "6.71",
    "C3": "6.20",
    "D1": "5.68",
    "D2": "5.16",
}


def _values(code: str, table: str | None) -> list[Decimal | None]:
    level = _LEVELS[code]
    series = level.base_salary_by_subsector[table] if table else level.base_salary
    return [p.value for p in series.periods]


@pytest.mark.parametrize(
    ("subsector", "month", "base"),
    [
        ("imprese_viaggi_turismo", 8, "1656.59"),
        ("imprese_viaggi_turismo", 9, "1686.59"),
        ("agenzie_viaggio_minori", 8, "1643.16"),
        ("agenzie_viaggio_minori", 9, "1673.16"),
        ("alberghi_minori", 4, "1663.21"),
        ("alberghi_minori", 5, "1698.04"),
        ("aria_aperta_minori", 9, "1699.88"),
        ("strutture_alberghiere", 9, "1706.59"),
        (None, 9, "1706.59"),
    ],
    ids=[
        "travel-august",
        "travel-september",
        "small-agency-august",
        "small-agency-september",
        "small-hotel-april",
        "small-hotel-may",
        "small-campsite",
        "hotel",
        "none",
    ],
)
def test_each_firm_pays_its_table(subsector: str | None, month: int, base: str) -> None:
    """The pay of level C2 before and after the increase of 2026."""
    result = run(
        "regular",
        month,
        ccnl=_CCNL,
        employment={"level_code": "C2"},
        employer={"subsector": subsector},
    )
    (item,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert item.amount == Decimal(base)


@pytest.mark.parametrize("code", _LEVELS)
def test_the_small_tables_are_the_full_ones_less_the_article(code: str) -> None:
    """Arts. 203 and 341 at every date; art. 203 lists no quadri."""
    cut = Decimal(_AGENCY_CUT.get(code, "0"))
    travel = _values(code, "imprese_viaggi_turismo")
    small = _values(code, "agenzie_viaggio_minori")
    assert small == [v - cut for v in travel if v is not None]
    assert len(small) == 5
    camp = _values(code, "aria_aperta_minori")
    general = _values(code, None)
    assert camp == [v - Decimal(_CAMPSITE_CUT[code]) for v in general if v is not None]
    assert len(camp) == 4


@pytest.mark.parametrize("code", _LEVELS)
def test_the_travel_firms_reach_the_general_pay_in_december_2027(code: str) -> None:
    """The last tranche brings every level to the same amount."""
    level = _LEVELS[code]
    travel = level.base_salary_by_subsector["imprese_viaggi_turismo"]
    last = date(2027, 12, 1)
    assert travel.value_at(last) == level.base_salary.value_at(last)
    assert travel.value_at(date(2027, 11, 1)) != level.base_salary.value_at(last)


@pytest.mark.parametrize("code", _LEVELS)
def test_the_small_hotels_start_from_their_own_pay(code: str) -> None:
    """The column "Dal 01/01/2025" of the circular, below the general one."""
    first = _values(code, "alberghi_minori")[0]
    assert first == Decimal(_HOTEL_FIRST[code])
    general = _values(code, None)[0]
    assert general is not None
    assert first < general


@pytest.mark.parametrize(
    ("subsector", "code", "increment"),
    [
        ("imprese_viaggi_turismo", "D2", "30.99"),
        ("agenzie_viaggio_minori", "C2", "33.06"),
        ("alberghi_minori", "D2", "30.47"),
    ],
    ids=["travel-D2", "small-agency-C2", "small-hotel-D2"],
)
def test_an_increment_of_the_travel_firms(
    subsector: str, code: str, increment: str
) -> None:
    """Hired in January 2023, one increment in 2026."""
    result = run(
        "regular",
        9,
        ccnl=_CCNL,
        hired=date(2023, 1, 1),
        employment={"level_code": code},
        employer={"subsector": subsector},
    )
    paid = [i.amount for i in result.pay_items if "seniority" in i.kind]
    assert paid == [Decimal(increment)]


@pytest.mark.parametrize(
    ("subsector", "day", "night"),
    [
        ("imprese_viaggi_turismo", "127.47", "147.09"),
        ("agenzie_viaggio_minori", "126.46", "145.92"),
        ("alberghi_minori", "128.34", "157.96"),
    ],
    ids=["travel", "small-agency", "small-hotel"],
)
def test_the_overtime_follows_the_comparto(
    subsector: str, day: str, night: str
) -> None:
    """The small firms keep the rates of their comparto."""
    paid = [
        amount(
            run(
                "regular",
                9,
                ccnl=_CCNL,
                events=(OvertimeEvent(date(2026, 9, 15), Decimal(10), kind=kind),),
                employment={"level_code": "C2"},
                employer={"subsector": subsector},
            ),
            "_evt0",
        )
        for kind in (OvertimeKind.WEEKDAY, OvertimeKind.NIGHT)
    ]
    assert paid == [Decimal(day), Decimal(night)]


@pytest.mark.parametrize(
    ("employer", "named"),
    [
        (
            {},
            (
                "(agenzie_viaggio_minori, alberghi_minori, aria_aperta_minori, "
                "aziende_intrattenimento, imprese_viaggi_turismo, "
                "pubblici_esercizi_terza_quarta_categoria, "
                "stabilimenti_balneari_terza_quarta_categoria)"
            ),
        ),
        ({"subsector": "imprese_viaggi_turismo"}, None),
        ({"subsector": "strutture_alberghiere"}, None),
    ],
    ids=["not-stated", "travel", "hotel"],
)
def test_a_firm_with_no_sub_sector_is_told_of_the_other_tables(
    employer: dict[str, str], named: str | None
) -> None:
    """Payable at the general 1,706.59, with a notice that names the others."""
    result = run(
        "regular",
        9,
        ccnl=_CCNL,
        employment={"level_code": "C2"},
        employer=employer,
    )

    messages = [
        n.message for n in result.notices if n.code == "pay_table_subsector_default"
    ]
    assert len(messages) == (0 if named is None else 1)
    assert all(str(named) in message for message in messages)
