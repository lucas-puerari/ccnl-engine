"""Building crafts, operai: team leaders, rail sites, hardship, leaves, courses.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
March 2026, level 3: 1,426.72 + 517.85 = 1,944.57 / 173 = 11.240289 an hour.

- Art. 77 (p. 120): caposquadra 10%, 194.46 on 173 hours, in the 4.95% and in the
  18.5% (art. 25 point 4, p. 54); 14% on several rail groups (p. 112), 272.24;
- Art. 24 B (p. 50): 15% of the hours worked on a rail site, 291.69;
- Art. 23 (pp. 45-47): 8 hours in rain (4%) and in a narrow excavation (13%), 17%,
  15.29; graves 8%, 7.19, or 17% in Ravenna, 15.29;
- Art. 4 (p. 29): 40 of 173 hours at level 4, (2,054.00 - 1,944.57) / 173 x 40;
- Art. 29 (p. 58): 104 hours for the marriage, 1,168.99, INPS included;
- Allegato S (p. 229): a course on a Saturday at the normal pay, 89.92;
- Art. 16 (p. 37): a profit of the piecework of 8% of the minimo;
- Arts. 11 and 12 (p. 35): eight hours of rain on the site, 73.12 and 33.83;
- Art. 8 (p. 33): 0.52 a night on the site.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import (
    BonusEvent,
    DisabilityPermitEvent,
    HardshipWorkEvent,
    InsuredPermitKind,
    TrainingHoursEvent,
    TravelAllowanceEvent,
    WeatherStopDay,
    WeatherStopEvent,
)
from italian_payroll_engine.inputs import LevelHours
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_THIRD = "edilizia-artigianato-cna 3 operaio"
_DAY, _EIGHT = date(2026, 3, 14), Decimal(8)


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("role", "code", "pay", "leave", "cassa"),
    [
        # 4.95% and 18.5% of 2,139.03 and of 2,216.81
        ("caposquadra", "CAPOSQUADRA", "194.46", "105.88", "395.72"),
        (
            "caposquadra_armamento_piu_gruppi",
            "CAPOSQUADRA_ARMAMENTO_PIU_GRUPPI",
            "272.24",
            "109.73",
            "410.11",
        ),
    ],
    ids=["10%", "14%"],
)
def test_the_team_leaders(
    role: str, code: str, pay: str, leave: str, cassa: str
) -> None:
    """The share of the point 3, then the two percentages on it too."""
    paid = _items(building_payslip(f"{_THIRD} {role}", hours=173))
    assert paid[f"allowance_{code}"] == Decimal(pay)
    assert paid["riposi_annui"] == Decimal(leave)
    assert paid["cassa_edile"] == Decimal(cassa)


def test_a_leader_of_the_first_level_has_the_pay_of_the_second() -> None:
    """Art. 77: "non inferiore a quella dell'operaio qualificato", and the 10%.

    1,795.42 less 1,609.88; 10%, 4.95% and 18.5% on 1,609.88 and on 1,770.87.
    """
    worker = "edilizia-artigianato-cna 1 operaio"
    plain = _items(building_payslip(worker, hours=173))
    paid = _items(building_payslip(f"{worker} caposquadra", hours=173))
    assert paid["allowance_CAPOSQUADRA_QUALIFIED_INTEGRATION"] == Decimal("185.54")
    assert paid["allowance_CAPOSQUADRA"] == Decimal("160.99")
    assert (plain["riposi_annui"], paid["riposi_annui"]) == (
        Decimal("79.69"),
        Decimal("87.66"),
    )
    assert (plain["cassa_edile"], paid["cassa_edile"]) == (
        Decimal("297.83"),
        Decimal("327.61"),
    )


def test_the_rail_site() -> None:
    """15% of 1,944.57, out of the 4.95% and of the 18.5%."""
    plain = _items(building_payslip(_THIRD, hours=173))
    paid = _items(building_payslip(f"{_THIRD} armamento_ferroviario", hours=173))
    assert paid["cantiere_ferroviario"] == Decimal("291.69")
    assert paid["riposi_annui"] == plain["riposi_annui"]
    assert paid["cassa_edile"] == plain["cassa_edile"]


@pytest.mark.parametrize(
    ("roles", "pay"),
    [("", "8.99"), (" caposquadra", "8.99"), (" armamento_ferroviario", "0")],
    ids=["operaio", "team_leader", "rail_site"],
)
def test_the_diaria(roles: str, pay: str) -> None:
    """Art. 24 A: 10% of the point 3 for eight hours; the rail 15% absorbs it."""
    trip = TravelAllowanceEvent(
        _DAY,
        1,
        outside_municipality=True,
        meals_lodging="none",
        overnight=False,
        worked_hours=_EIGHT,
    )
    plain = building_payslip(_THIRD + roles, hours=160)
    paid = building_payslip(_THIRD + roles, hours=160, events=(trip,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("conditions", "province", "pay"),
    [
        (("pioggia_neve", "scavo_oltre_3_50"), "IT-RM", "15.29"),
        (("scavo_cimiteri",), "IT-RM", "7.19"),
        (("scavo_cimiteri",), "IT-RA", "15.29"),
        # 16 and 28 in the signed text; the print has 17 and 35
        (("lavori_in_acqua",), "IT-RM", "14.39"),
        (("lavori_in_acqua",), "IT-RA", "25.18"),
        # nothing says that the higher absorbs the lower: 16% and 5%
        (("demolizione_pericolanti", "martelli_pneumatici"), "IT-RM", "18.88"),
    ],
    ids=[
        "rain_and_digging",
        "graves",
        "graves_extra",
        "water",
        "water_extra",
        "two_together",
    ],
)
def test_the_hardship(conditions: tuple[str, ...], province: str, pay: str) -> None:
    """Art. 23: each share on the eight hours, added up."""
    work = HardshipWorkEvent(_DAY, _EIGHT, conditions)
    plain = building_payslip(_THIRD, hours=160, province=province)
    paid = building_payslip(_THIRD, hours=160, province=province, events=(work,))
    gained = paid.period_gross - plain.period_gross
    assert abs(gained - Decimal(pay)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("rates", "pay"),
    [
        ({"galleria_manutenzione": "0.18"}, "16.19"),
        ({"galleria_manutenzione": "0.18", "galleria_eccezionale": "0.20"}, "34.17"),
    ],
    ids=["maintenance", "exceptional"],
)
def test_the_gallery_is_at_the_local_rate(rates: dict[str, str], pay: str) -> None:
    """Art. 23 B: at most 18%, and 20% more for the exceptional hardship."""
    work = HardshipWorkEvent(
        _DAY,
        _EIGHT,
        tuple(rates),
        local_rates={code: Decimal(rate) for code, rate in rates.items()},
    )
    plain = building_payslip(_THIRD, hours=160)
    paid = building_payslip(_THIRD, hours=160, events=(work,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


def test_the_hours_at_a_higher_level() -> None:
    """Art. 4: 1,426.72 x 133 + 1,533.88 x 40, over 173, each to the cent."""
    at_4 = (LevelHours("4", Decimal(40)),)
    paid = _items(building_payslip(_THIRD, hours=173, at_levels=at_4))
    assert paid["base_salary"] == Decimal("1451.49")
    assert paid["allowance_CONTINGENZA"] == Decimal("518.38")


@pytest.mark.parametrize(
    ("weekly", "pay"), [(None, "1168.99"), (20, "584.50")], ids=["whole", "half_time"]
)
def test_the_marriage_leave(weekly: int | None, pay: str) -> None:
    """Art. 29: 104 hours of the point 3, the allowance of INPS a part of them."""
    leave = DisabilityPermitEvent(
        tuple(date(2026, 3, day) for day in range(2, 17)),
        kind=InsuredPermitKind.MARRIAGE,
    )
    result = building_payslip(_THIRD, hours=88, weekly=weekly, events=(leave,))
    paid = {i.item_id.split("_evt0_")[-1]: i.amount for i in result.pay_items}
    assert abs(paid["inps"] + paid["intg"] - Decimal(pay)) <= Decimal("0.01")


def test_a_course_on_a_saturday() -> None:
    """Eight normal hours, no premium and nothing to the Cassa Edile."""
    plain = _items(building_payslip(_THIRD, hours=160))
    course = building_payslip(
        _THIRD, hours=160, events=(TrainingHoursEvent(_DAY, _EIGHT),)
    )
    paid = _items(course)
    assert paid["cassa_edile"] == plain["cassa_edile"]
    extra = course.period_gross - building_payslip(_THIRD, hours=160).period_gross
    assert extra == Decimal("89.92")


def test_the_profit_of_the_piecework() -> None:
    """8% of 1,426.72, 114.14 a month, in the 4.95% and in the 18.5%."""
    profit = IndividualElement("utile_cottimo", Decimal("114.14"), extra_months=False)
    paid = _items(building_payslip(_THIRD, hours=173, individual=(profit,)))
    assert paid["allowance_utile_cottimo"] == Decimal("114.14")
    assert paid["riposi_annui"] == Decimal("101.91")
    assert paid["cassa_edile"] == Decimal("380.86")


def test_the_nights_on_the_site() -> None:
    """Twenty nights at 0.52, out of the two percentages."""
    nights = BonusEvent(_DAY, Decimal("10.40"))
    plain = building_payslip(_THIRD, hours=160)
    paid = building_payslip(_THIRD, hours=160, events=(nights,))
    assert paid.period_gross - plain.period_gross == Decimal("10.40")


def test_a_day_of_rain_on_the_site() -> None:
    """The integration advanced and the rest of the hour paid by the firm.

    1,708.44 / 176 hours = 9.7070 (INPS circ. 4/2026), less 5.84%: 73.12.  The hour
    is 1,954.90 / 173 and the 23.45% of 11.2403, 13.9358: 4.2288 more, 33.83.
    """
    rain = WeatherStopEvent((WeatherStopDay(date(2026, 3, 3), _EIGHT, _EIGHT),))
    result = building_payslip(_THIRD, hours=168, events=(rain,))
    paid = {item.kind: item.amount for item in result.pay_items}
    assert paid["maternity_item"] == Decimal("73.12")
    assert paid["absence_integration_item"] == Decimal("33.83")
