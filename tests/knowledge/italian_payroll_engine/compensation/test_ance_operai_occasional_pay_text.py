"""Edilizia ANCE operai: sums and hours the caller states.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages.
The hour of level 3 in March 2026 is 1,971.72 / 173 = 11.397225.

- p. 15, Art. 13: "un utile non inferiore all'8% dei minimi di paga base", and
  5% for a concottimista; p. 19: the 18.5% "va computata anche sull'utile
  effettivo di cottimo";
- p. 12, Art. 6: "un compenso forfetario di € 0,52 giornaliere";
- pp. 28-29, Art. 22: a daily sum "da stabilirsi caso per caso" and an "una
  tantum" agreed with the firm;
- p. 29, Art. 23: the local rates of the high mountain and of the malarial zone;
- p. 41, Art. 39-bis: 100 euro at the end of twelve months, with no incidence;
- pp. 94-95, Arts. 104 and 105: the elements of point 3 of Art. 24, the 4.95%
  and the 18.5% on the hours of assembly and of the union offices;
- p. 292, Allegato 32: the Saturday course at the normal pay, no overtime and
  nothing to the Cassa Edile.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import (
    BonusEvent,
    HardshipWorkEvent,
    OvertimeEvent,
    TrainingHoursEvent,
    TravelAllowanceEvent,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 14)
_EIGHT = Decimal(8)
_EXTRA = BonusEvent | HardshipWorkEvent | TrainingHoursEvent | TravelAllowanceEvent


def _items(*events: _EXTRA, hours: int = 176) -> dict[str, Decimal]:
    result = building_payslip("edilizia-ance 3 operaio", hours=hours, events=events)
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }


@pytest.mark.parametrize(
    "amount",
    # the prize, and twenty nights on the site at 0.52
    [Decimal(100), Decimal("10.40")],
    ids=["entry_prize", "nights_on_the_site"],
)
def test_a_sum_of_the_ccnl_has_no_incidence(amount: Decimal) -> None:
    """Paid whole, out of the 4.95%, the 18.5% and the TFR."""
    plain, paid = _items(), _items(BonusEvent(_DAY, amount))
    assert paid["2026-03-regular_evt0"] == amount
    assert paid["riposi_annui"] == plain["riposi_annui"] == Decimal("99.32")
    assert paid["cassa_edile"] == plain["cassa_edile"] == Decimal("371.18")
    # the TFR loses the 0.50% of the higher INPS base and gains nothing
    assert Decimal(0) <= plain["tfr"] - paid["tfr"] <= Decimal("0.50")


@pytest.mark.parametrize(
    ("days", "daily", "taxed"),
    [(2, "50", "50.00"), (1, "1000", "500.00")],
    ids=["days_of_the_journey", "una_tantum"],
)
def test_a_transfer_is_half_taxed(days: int, daily: str, taxed: str) -> None:
    """The agreed sums, half out of the income (art. 51 c. 7 TUIR)."""
    event = TravelAllowanceEvent(
        _DAY,
        days,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal(daily),
        relocation=True,
    )
    result = building_payslip("edilizia-ance 3 operaio", hours=176, events=(event,))
    (item,) = (i for i in result.pay_items if i.kind == "travel_allowance_item")
    assert item.amount == days * Decimal(daily)
    assert item.taxable_amount == Decimal(taxed)


@pytest.mark.parametrize(
    ("condition", "rate", "pay"),
    [("alta_montagna", "0.15", "13.68"), ("zona_malarica", "0.10", "9.12")],
)
def test_the_local_rate_of_a_place(condition: str, rate: str, pay: str) -> None:
    """Eight hours x 11.397225 x the rate the territory agreed."""
    event = HardshipWorkEvent(
        _DAY, _EIGHT, (condition,), local_rates={condition: Decimal(rate)}
    )
    assert _items(event)[f"2026-03-regular_evt0_{condition}"] == Decimal(pay)


def test_eight_paid_hours_of_leave() -> None:
    """168 worked and 8 of assembly are 176: minimo and contingenza of 8 more.

    8.40 x 8 = 67.20 and 3.00 x 8 = 24.00.

    The 4.95% goes from 94.80 to 99.32 and the 18.5% from 354.31 to 371.18.
    """
    worked, paid = _items(hours=168), _items(hours=168 + 8)
    gained = {
        code: paid[code] - worked[code]
        for code in ("base_salary", "allowance_CONTINGENZA")
    }
    assert gained == {
        "base_salary": Decimal("67.20"),
        "allowance_CONTINGENZA": Decimal("24.00"),
    }
    assert (worked["riposi_annui"], paid["riposi_annui"]) == (
        Decimal("94.80"),
        Decimal("99.32"),
    )
    assert (worked["cassa_edile"], paid["cassa_edile"]) == (
        Decimal("354.31"),
        Decimal("371.18"),
    )


def test_a_course_on_a_saturday() -> None:
    """Eight hours at 11.397225: 91.18, no premium and nothing to the Cassa."""
    plain, paid = _items(), _items(TrainingHoursEvent(_DAY, _EIGHT))
    assert paid["2026-03-regular_evt0_training"] == Decimal("91.18")
    assert paid["riposi_annui"] == plain["riposi_annui"]
    assert paid["cassa_edile"] == plain["cassa_edile"]


@pytest.mark.parametrize(
    ("monthly", "profit", "leave", "cassa", "overtime"),
    [
        # 116.20 x 176 / 173 = 118.22, on 2,006.40 + 118.22 = 2,124.62
        ("116.20", "118.22", "105.17", "393.05", "130.34"),
        # 72.63 x 176 / 173 = 73.89, on 2,080.29
        ("72.63", "73.89", "102.97", "384.85", "127.62"),
    ],
    ids=["piece_worker_8", "helper_5"],
)
def test_the_profit_of_the_piecework(
    monthly: str, profit: str, leave: str, cassa: str, overtime: str
) -> None:
    """8% or 5% of 1,452.56 a month, by the hour, as an element of the worker.

    The 4.95% and the 18.5% count it, and so does an hour of overtime:
    8 x (1,971.72 + 116.20) / 173 x 1.35 = 130.34.
    """
    result = building_payslip(
        "edilizia-ance 3 operaio",
        hours=176,
        events=(OvertimeEvent(_DAY, _EIGHT),),
        individual=(
            IndividualElement("utile_cottimo", Decimal(monthly), extra_months=False),
        ),
    )
    paid = {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}
    assert paid["allowance_utile_cottimo"] == Decimal(profit)
    assert paid["riposi_annui"] == Decimal(leave)
    assert paid["cassa_edile"] == Decimal(cassa)
    assert paid["2026-03-regular_evt0"] == Decimal(overtime)


def test_the_percentages_of_a_half_time() -> None:
    """Art. 78 (p. 69): 88 hours of 20 a week, half of the 176 of 40.

    11.40 x 88 = 1,003.20: 4.95% is 49.66 and 18.5% is 185.59.
    """
    result = building_payslip("edilizia-ance 3 operaio", hours=88, weekly=20)
    paid = {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}
    assert paid["riposi_annui"] == Decimal("49.66")
    assert paid["cassa_edile"] == Decimal("185.59")


@pytest.mark.parametrize(
    ("province", "conditions", "shares"),
    [
        (
            "IT-NA",
            ("scavo_cimiteri", "martelli_pneumatici"),
            {"scavo_cimiteri": "8.22"},
        ),
        (
            "IT-NA",
            ("martelli_pneumatici", "pioggia_neve"),
            {"martelli_pneumatici": "5.13", "pioggia_neve": "4.11"},
        ),
        (
            "IT-GE",
            ("scavo_cimiteri", "pioggia_neve"),
            {"scavo_cimiteri": "15.50", "pioggia_neve": "4.56"},
        ),
    ],
    ids=["the-higher-absorbs", "the-rain-adds", "situazione-extra"],
)
def test_the_percentages_of_hardship(
    province: str, conditions: tuple[str, ...], shares: dict[str, str]
) -> None:
    """Art. 20 (p. 21): 5% and 8%, rain 4% on top; Genova 17% and 5%.

    Eight hours at 11.397225, and 1.439 more of territorial allowance in Napoli.
    """
    event = HardshipWorkEvent(_DAY, _EIGHT, conditions)
    items = building_payslip(
        "edilizia-ance 3 operaio", hours=176, province=province, events=(event,)
    ).pay_items
    prefix = "2026-03-regular_evt0_"

    assert {
        i.item_id.removeprefix(prefix): i.amount
        for i in items
        if i.item_id.startswith(prefix)
    } == {code: Decimal(amount) for code, amount in shares.items()}
