"""Building cooperatives and PMI, operai: rail sites, trasferta, hardship, cottimo.

Cooperatives: text of 24 May 2004 (CNEL 657), minimi of March 2026.  PMI: text of 15
April 2025 (PDF pages).  Level 3: 1,445.31 + 519.54 = 1,964.85 and 1,414.38 + 520.00 =
1,934.38, over 173 11.357514 and 11.181387 an hour.

- Art. 61 n. 2 and Art. 21 B (p. 52): 15% of the hours worked on a rail site;
- Art. 61 n. 1 and Art. 21 A (pp. 49-50): 10% of the hours of a trasferta;
- Arts. 60 and 20 (pp. 45-49): the hardship, the higher absorbing the lower but for
  the rain; wells to 10 metres 17% and 19%, lines 15% in the cooperatives alone;
- Arts. 44 and 3 (p. 28): 40 of 173 hours at level 4;
- 2022 p. 5 and Art. 93 (p. 160): a course on a Saturday at the normal pay;
- Arts. 53 and 13 (p. 37): 23% of minimo and contingenza, or 8% and 5% of the minimo;
- Arts. 46 ter and 6 (pp. 31-32): the custodians, 90% of the paga base of level 1;
- 2022 p. 10: 100 euro at the end of the first twelve months in the sector.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    BonusEvent,
    HardshipWorkEvent,
    TrainingHoursEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import LevelHours
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_COOP = "edilizia-cooperative-ancpl 3 operaio"
_PMI = "edilizia-pmi-confapi-aniem 3 operaio"
_BOTH = pytest.mark.parametrize("worker", [_COOP, _PMI], ids=["coop", "pmi"])
_DAY, _EIGHT, _CENT = date(2026, 3, 14), Decimal(8), Decimal("0.01")


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("worker", "pay"), [(_COOP, "294.73"), (_PMI, "290.16")], ids=["coop", "pmi"]
)
def test_the_rail_site(worker: str, pay: str) -> None:
    """15% of the month, out of the 4.95% and of the 18.5%."""
    plain = _items(building_payslip(worker, hours=173))
    paid = _items(building_payslip(f"{worker} armamento_ferroviario", hours=173))
    assert paid["cantiere_ferroviario"] == Decimal(pay)
    assert paid["riposi_annui"] == plain["riposi_annui"]
    assert paid["cassa_edile"] == plain["cassa_edile"]


@pytest.mark.parametrize(
    ("worker", "overnight", "pay"),
    [
        (_COOP, False, "9.09"),
        (_COOP, True, "0"),
        (f"{_COOP} armamento_ferroviario", False, "0"),
        (_PMI, False, "8.95"),
        (_PMI, True, "0"),
        (f"{_PMI} caposquadra", False, "8.95"),
        (f"{_PMI} armamento_ferroviario", False, "0"),
    ],
    ids=[
        "coop",
        "coop_night",
        "coop_rail",
        "pmi",
        "pmi_night",
        "pmi_leader",
        "pmi_rail",
    ],
)
def test_the_diaria(worker: str, overnight: bool, pay: str) -> None:
    """10% of eight hours; none with the night away nor on a rail site."""
    trip = TravelAllowanceEvent(
        _DAY,
        1,
        outside_municipality=True,
        meals_lodging="both" if overnight else "none",
        overnight=overnight,
        documented_expenses=Decimal(90) if overnight else Decimal(0),
        worked_hours=_EIGHT,
    )
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=(trip,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "conditions", "province", "pay"),
    [
        (_COOP, ("pioggia_neve", "scavo_oltre_3_50"), "IT-RM", "15.45"),
        (_COOP, ("scavo_cimiteri",), "IT-RM", "7.27"),
        (_COOP, ("scavo_cimiteri",), "IT-RA", "15.45"),
        (_COOP, ("demolizione_pericolanti", "martelli_pneumatici"), "IT-RM", "14.54"),
        (_COOP, ("demolizione_pericolanti",), "IT-RA", "20.90"),
        (_COOP, ("piani_inclinati",), "IT-RA", "19.99"),
        (_COOP, ("pozzi_3_50_10",), "IT-RM", "15.45"),
        (_COOP, ("linee_elettriche",), "IT-RM", "13.63"),
        (_COOP, ("cassoni_fino_10",), "IT-RM", "49.06"),
        (_PMI, ("pioggia_neve", "scavo_oltre_3_50"), "IT-RM", "15.21"),
        (_PMI, ("scavo_cimiteri",), "IT-RA", "15.21"),
        (_PMI, ("demolizione_pericolanti", "martelli_pneumatici"), "IT-RM", "14.31"),
        (_PMI, ("demolizione_pericolanti",), "IT-RA", "19.68"),
        (_PMI, ("piani_inclinati",), "IT-RA", "20.57"),
        (_PMI, ("pozzi_3_50_10",), "IT-RM", "17.00"),
        (_PMI, ("cassoni_fino_10",), "IT-RM", "48.30"),
    ],
)
def test_the_hardship(
    worker: str, conditions: tuple[str, ...], province: str, pay: str
) -> None:
    """Eight hours at the share of the condition, or of the higher one."""
    work = HardshipWorkEvent(_DAY, _EIGHT, conditions)
    plain = building_payslip(worker, hours=160, province=province)
    paid = building_payslip(worker, hours=160, province=province, events=(work,))
    assert abs(paid.period_gross - plain.period_gross - Decimal(pay)) <= _CENT


@pytest.mark.parametrize(
    ("worker", "hours", "pay"),
    [(_COOP, 2, "90.86"), (_COOP, 1, "45.43"), (_PMI, 2, "89.45"), (_PMI, 1, "44.73")],
    ids=["coop", "coop_half", "pmi", "pmi_half"],
)
def test_a_day_of_dives(worker: str, hours: int, pay: str) -> None:
    """100% of eight hours from an hour and a half under water, of four below it."""
    work = HardshipWorkEvent(
        _DAY, _EIGHT, ("palombaro",), dives=1, dive_hours=Decimal(hours)
    )
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=(work,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "code", "rate", "pay"),
    [
        (_COOP, "galleria_rivestimento", "0.20", "18.17"),
        (_PMI, "galleria_rivestimento", "0.26", "23.26"),
        (_COOP, "alta_montagna", "0.10", "9.09"),
        (_PMI, "alta_montagna", "0.10", "8.95"),
        (_COOP, "zona_malarica", "0.05", "4.54"),
        (_PMI, "zona_malarica", "0.05", "4.47"),
    ],
)
def test_the_rates_of_the_local_agreement(
    worker: str, code: str, rate: str, pay: str
) -> None:
    """The caller states the rate the province sets."""
    work = HardshipWorkEvent(_DAY, _EIGHT, (code,), local_rates={code: Decimal(rate)})
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=(work,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "over"), [(_COOP, "0.21"), (_PMI, "0.27")], ids=["coop", "pmi"]
)
def test_the_gallery_has_a_maximum(worker: str, over: str) -> None:
    """20% in the text of the cooperatives, 26% in that of the PMI."""
    code = "galleria_rivestimento"
    work = HardshipWorkEvent(_DAY, _EIGHT, (code,), local_rates={code: Decimal(over)})
    with pytest.raises(InvalidInputError):
        building_payslip(worker, hours=160, events=(work,))


@pytest.mark.parametrize(
    ("worker", "base", "contingenza"),
    [(_COOP, "1470.38", "520.04"), (_PMI, "1439.54", "520.50")],
    ids=["coop", "pmi"],
)
def test_the_hours_at_a_higher_level(worker: str, base: str, contingenza: str) -> None:
    """133 hours at level 3 and 40 at level 4, over 173, each to the cent."""
    at_4 = (LevelHours("4", Decimal(40)),)
    paid = _items(building_payslip(worker, hours=173, at_levels=at_4))
    assert paid["base_salary"] == Decimal(base)
    assert paid["allowance_CONTINGENZA"] == Decimal(contingenza)


@pytest.mark.parametrize(
    ("worker", "pay"), [(_COOP, "90.86"), (_PMI, "89.45")], ids=["coop", "pmi"]
)
def test_a_course_on_a_saturday(worker: str, pay: str) -> None:
    """Eight normal hours, no premium and nothing to the Cassa."""
    course = (TrainingHoursEvent(_DAY, _EIGHT),)
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=course)
    assert paid.period_gross - plain.period_gross == Decimal(pay)
    assert _items(paid)["cassa_edile"] == _items(plain)["cassa_edile"]


@pytest.mark.parametrize(
    ("worker", "profit", "said"),
    [
        (_COOP, "451.90", 1),
        (_COOP, "451.92", 0),
        (_PMI, "113.14", 1),
        (_PMI, "113.15", 0),
        (f"{_PMI} concottimista", "70.71", 1),
        (f"{_PMI} concottimista", "70.72", 0),
    ],
    ids=["coop_under", "coop_at_23", "under", "at_8", "helper_under", "helper_at_5"],
)
def test_a_profit_under_the_minimum_is_said(
    worker: str, profit: str, said: int
) -> None:
    """451.92 is 23% of 1,964.85; 113.15 and 70.72 are 8% and 5% of 1,414.38."""
    result = building_payslip(
        worker,
        hours=173,
        individual=(
            IndividualElement("utile_cottimo", Decimal(profit), extra_months=False),
        ),
    )
    codes = [n.code for n in result.notices]
    assert codes.count("piecework_below_minimum") == said


@_BOTH
def test_a_sum_agreed_or_of_the_nights_on_the_site(worker: str) -> None:
    """Twenty nights at 0.52, out of the two percentages."""
    nights = BonusEvent(_DAY, Decimal("10.40"))
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=(nights,))
    assert paid.period_gross - plain.period_gross == Decimal("10.40")


@pytest.mark.parametrize(
    ("worker", "hours", "base", "contingenza"),
    [
        # 0.9 x 1,135.21 / 173 and 513.73 / 173, for 208 hours
        ("edilizia-cooperative-ancpl D1 operaio", 208, "1228.39", "617.66"),
        # 5.66 an hour, 513.46 / 208
        ("edilizia-pmi-confapi-aniem D1 operaio", 208, "1177.28", "513.46"),
    ],
    ids=["coop", "pmi"],
)
def test_the_custodians(worker: str, hours: int, base: str, contingenza: str) -> None:
    """Row b) of the table A, 90% of the paga base of level 1."""
    paid = _items(building_payslip(worker, hours=hours, weekly=48, full_week=48))
    assert paid["base_salary"] == Decimal(base)
    assert paid["allowance_CONTINGENZA"] == Decimal(contingenza)


def test_the_entry_premium_has_no_incidence() -> None:
    """100 euro, out of the 4.95%, of the 18.5% and of the TFR."""
    prize = BonusEvent(_DAY, Decimal(100))
    plain = _items(building_payslip(_COOP, hours=173))
    paid = _items(building_payslip(_COOP, hours=173, events=(prize,)))
    assert Decimal(100) in set(paid.values()) - set(plain.values())
    for item in ("riposi_annui", "cassa_edile"):
        assert paid[item] == plain[item]
