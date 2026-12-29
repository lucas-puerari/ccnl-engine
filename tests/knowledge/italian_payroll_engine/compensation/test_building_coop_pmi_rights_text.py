"""Building cooperatives and PMI: holidays on a Sunday, higher category, part time.

Cooperatives: text of 24 May 2004 (CNEL 657); PMI: text of 15 April 2025 (PDF pages).
Level 5 of the impiegati in 2026: 2,271.20 and 2,166.62; level 6: 2,584.65 and 2,499.48.

- Arts. 84 and 61 (p. 93): a holiday on a Sunday pays a twenty-fifth of the month more;
- Arts. 94 and 59 (p. 92): the days in a higher category at the pay of it;
- Art. 96 bis (p. 172): the pay of a part time in proportion;
- Art. 47: shifts of six hours on six days, 6%;
- Art. 57 (p. 91) and Art. 76 (p. 102): the 140.00 of a quadro in the transfer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.events import (
    ShiftKind,
    ShiftWorkEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SecondLevelAgreement,
    SecondLevelElement,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_CO, _PM = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"


@pytest.mark.parametrize(
    ("ccnl", "quota"), [(_CO, "90.85"), (_PM, "86.66")], ids=["coop", "pmi"]
)
def test_a_holiday_on_a_sunday(ccnl: str, quota: str) -> None:
    """1 November 2026 is a Sunday: a twenty-fifth, and one for the fourth."""
    paid = {
        i.item_id.split("_2026")[0]: i.amount
        for i in building_payslip(f"{ccnl} 5 impiegato", 11).pay_items
        if "november" in i.item_id or "holiday" in i.item_id
    }
    assert paid == {
        "sunday_holiday": Decimal(quota),
        "ex_november_fourth": Decimal(quota),
    }


@pytest.mark.parametrize(
    ("ccnl", "gross"), [(_CO, "2399.43"), (_PM, "2302.79")], ids=["coop", "pmi"]
)
def test_the_days_in_a_higher_category(ccnl: str, gross: str) -> None:
    """Nine of the 22 days of March at level 6."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code="5",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 5, 1), None),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "5"),
                MonthSegment(date(2026, 3, 10), "6"),
                MonthSegment(date(2026, 3, 21), "5"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert abs(result.period_gross - Decimal(gross)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("worker", "hours", "gross"),
    [
        (f"{_PM} 5 impiegato", None, "1083.31"),
        # 86 x 11.181387 x 1.2345 and 86 of 173 hours of EDR
        (f"{_PM} 3 operaio", 86, "1192.23"),
    ],
    ids=["impiegato", "operaio"],
)
def test_a_part_time_of_twenty_hours(
    worker: str, hours: int | None, gross: str
) -> None:
    """Half of the month, or the hours worked."""
    result = building_payslip(worker, hours=hours, weekly=20)
    assert abs(result.period_gross - Decimal(gross)) <= Decimal("0.02")


@pytest.mark.parametrize(
    ("kind", "role", "pay"),
    [
        (ShiftKind.DAY, "", "8.18"),
        (ShiftKind.NIGHT, "", "10.90"),
        (ShiftKind.DAY, " turni_sei_per_sei", "1.18"),
        (ShiftKind.NIGHT, " turni_sei_per_sei", "1.18"),
    ],
    ids=["day", "night", "day_six", "night_six"],
)
def test_the_shifts_of_the_cooperatives(kind: ShiftKind, role: str, pay: str) -> None:
    """9% and 12% of eight hours at 11.357514; 6% less the rests absorbed.

    Eight of the 36 hours absorb 88 / 52 x 8 / 36 = 0.376068 hours: 5.45 - 4.27.
    """
    worker = f"{_CO} 3 operaio{role}"
    shift = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=kind)
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=(shift,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


def test_a_week_of_six_hour_shifts_absorbs_the_rests() -> None:
    """24.53 of 6% on 36 hours, less 88 / 52 hours of 11.357514: 19.22."""
    shift = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(36), kind=ShiftKind.DAY)
    worker = f"{_CO} 3 operaio turni_sei_per_sei"
    plain = building_payslip(worker, hours=160)
    paid = building_payslip(worker, hours=160, events=(shift,))
    assert paid.period_gross - plain.period_gross == Decimal("5.31")
    rests = {
        name: next(i.amount for i in run.pay_items if "riposi_annui" in i.item_id)
        for name, run in (("plain", plain), ("paid", paid))
    }
    assert rests == {"plain": Decimal("89.95"), "paid": Decimal("70.73")}


def test_the_transfer_of_a_quadro_of_the_pmi() -> None:
    """Half of 2,175.96 + 535.12 + 140.00 = 2,851.08."""
    worker = f"{_PM} 7 quadro quadro"
    moved = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        relocation=True,
        dependants=0,
        dependent_children=0,
    )
    plain = building_payslip(worker)
    paid = building_payslip(worker, events=(moved,))
    assert paid.period_gross - plain.period_gross == Decimal("1425.54")


def test_the_fund_of_a_part_time_impiegato() -> None:
    """Allegato Y, point 7 (p. 245): 15.00 of level 5, half on twenty hours."""
    worker = f"{_PM} 5 impiegato"
    full = building_payslip(worker)
    half = building_payslip(worker, weekly=20)
    paid = [
        sum(
            e.amount
            for e in result.ledger_entries
            if e.account == "pension_fund_employer"
        )
        for result in (full, half)
    ]
    assert paid == [Decimal("15.00"), Decimal("7.50")]


def test_the_evr_of_an_impiegato_of_the_cooperatives() -> None:
    """Art. 81: the sum of the province, alone in the month."""
    worker = f"{_CO} 5 impiegato"
    element = SecondLevelElement(
        code="evr",
        monthly=Decimal("40.00"),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2025, 1, 1),
        extra_months=False,
        tfr_relevant=False,
    )
    paid = building_payslip(worker, elements=(element,))
    plain = building_payslip(worker)
    assert paid.period_gross - plain.period_gross == Decimal("40.00")
