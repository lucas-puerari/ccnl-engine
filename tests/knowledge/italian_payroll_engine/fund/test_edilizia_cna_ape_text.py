"""Building crafts, operai: the A.P.E. contribution and the suspended FIO.

Accord of 8 October 2025 (Allegato 49 of the coordinated text of the industry, PDF
pp. 330-336), signed by ANAEPA, CNA Costruzioni, FIAE and CLAAI too: the rate of each
region from 1 October 2025; the 0.10% of the FIO suspended for 2026 and 2027.

- Art. 31 (print of 20 May 2025, PDF pp. 59-60): on the elements of point 3 of art. 25
  for the ordinary hours and the holidays, 1,944.57 on 173 hours at level 3; "a 160
  ore dal 1 ottobre 2024" at the least;
- accord of 31 January 2018, tabella 2 and point 4: an hour of the least contribution
  is 10.00 euro; none for a hire after the 13th or an end before the 19th or 60
  hours of absence.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import BilateralFundEvent, HardshipWorkEvent
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_THIRD = "edilizia-artigianato-cna 3 operaio"


def _charged(result: PeriodResult, code: str) -> Decimal:
    items = result.pay_items
    return sum((i.amount for i in items if i.item_id.startswith(code)), Decimal(0))


@pytest.mark.parametrize(
    ("province", "charged"),
    [
        # 1,944.57 x 3.04%, 2.43%, 2.83% and 2.11%
        ("IT-VR", "59.11"),
        ("IT-RM", "47.25"),
        ("IT-SO", "55.03"),
        ("IT-PZ", "41.03"),
    ],
)
def test_the_rate_of_the_region(province: str, charged: str) -> None:
    """The firm pays it, the worker nothing."""
    result = building_payslip(_THIRD, hours=173, province=province)
    assert _charged(result, "ape_") == Decimal(charged)


def test_a_holiday_is_in_the_base() -> None:
    """1,944.57 x 181 / 173 x 3.04%."""
    result = building_payslip(_THIRD, hours=173, holidays=1, province="IT-VR")
    assert _charged(result, "ape_") == Decimal("61.85")


@pytest.mark.parametrize(
    ("hired", "ended", "charged"),
    [
        (date(2025, 5, 1), None, "49"),
        (date(2026, 3, 16), None, "41.00"),
        (date(2025, 5, 1), date(2026, 3, 16), "41.00"),
    ],
    ids=["whole_month", "hired_inside", "ended_inside"],
)
def test_the_least_of_160_hours(hired: date, ended: date | None, charged: str) -> None:
    """120 hours at Verona: 1,600.00 x 3.04% to the euro, or 1,348.83 x 3.04%."""
    result = building_payslip(
        _THIRD, hours=120, province="IT-VR", hired=hired, ended=ended
    )
    assert _charged(result, "ape_") == Decimal(charged)


def test_no_least_contribution_with_sixty_hours_away() -> None:
    """80 hours in the month: 899.23 x 3.04%."""
    result = building_payslip(_THIRD, hours=80, province="IT-VR")
    assert _charged(result, "ape_") == Decimal("27.34")


def test_the_home_cassa_in_the_first_three_periods_of_a_transfer() -> None:
    """Allegato C-2025, PDF pp. 240-242: 1,944.57 x 2.43% of Rome, works at Ravenna.

    The premium of the water stays that of Ravenna: 1,944.57 / 173 x 8 x 28%.
    """
    events = (
        BilateralFundEvent(date(2026, 3, 31), Decimal(0), Decimal("47.25"), fund="ape"),
        HardshipWorkEvent(date(2026, 3, 10), Decimal(8), ("lavori_in_acqua",)),
    )
    result = building_payslip(_THIRD, hours=173, province="IT-RA", events=events)
    amounts = {i.item_id: i.amount for i in result.pay_items}
    assert _charged(result, "ape_") == Decimal(0)
    assert amounts["2026-03-regular_evt0_er"] == Decimal("47.25")
    assert amounts["2026-03-regular_evt1_lavori_in_acqua"] == Decimal("25.18")


def test_every_province_has_its_region() -> None:
    """107 provinces in 20 tables; the rates before the 15% are higher."""
    tables = load_territorial_tables("edilizia-artigianato")
    assert (len(tables), sum(len(t.provinces) for t in tables)) == (20, 107)
    for table in tables:
        rate = table.elements[0].employer_rate
        assert rate is not None
        before, after = (
            rate.value_at(date(2025, 9, 30)),
            rate.value_at(date(2025, 10, 1)),
        )
        assert abs(before * Decimal("0.85") - after) <= Decimal("0.00006")


@pytest.mark.parametrize(
    ("day", "rate"),
    [
        (date(2025, 12, 31), "0.0010"),
        (date(2026, 1, 1), "0"),
        (date(2027, 12, 31), "0"),
        (date(2028, 1, 1), "0.0010"),
    ],
)
def test_the_fio_is_suspended_for_two_years(day: date, rate: str) -> None:
    """Point 10 of the accord of 8 October 2025 (PDF p. 332)."""
    funds = load_ccnl("edilizia-artigianato-cna").parameters.health_funds
    fio = next(f for f in funds if f.code == "fondo_incentivo_occupazione")
    assert fio.employer is not None
    assert fio.employer.rate is not None
    assert fio.employer.rate.value_at(day) == Decimal(rate)


def test_no_fio_is_paid_in_2026() -> None:
    """Nothing on the payslip of March 2026."""
    result = building_payslip(_THIRD, hours=173)
    assert _charged(result, "fondo_incentivo") == 0
