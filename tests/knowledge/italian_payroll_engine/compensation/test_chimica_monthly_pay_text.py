"""Chimica: the monthly pay, its elements and the thirteenth.

- TEM, minimo and IPO, of the renewal of 15 April 2025, PDF p. 48; EDR from
  1 July 2027, p. 49.  Art. 15 B 2 (CCNL 2018, p. 67): the EDR has no effect
  on the TFR and is due "indipendentemente dalle assenze [...] salvo i casi
  che non comportino alcuna retribuzione [...] per l'intero mese".
- Art. 15 B 3 (p. 70): 190 EUR to the quadri of category A, 100 to category B.
- Art. 50 (p. 132): where no premio is agreed, A 41 EUR, B 37, C 33, D 31, E 26,
  F 21; not in the closed list of the TFR (art. 42, p. 98).
- Art. 3 A 7 (pp. 16-17): two equal halves at the minimo without the IPO, the
  first one category below.  From July 2026: E 1,856.87, D 2,053.03.
- Art. 17 (pp. 72-73): a month of "retribuzione globale mensile di fatto", in
  twelfths, "computando come mese intero la frazione di mese superiore a 15
  giorni".
- Art. 16 1 b) (p. 71): the hours not worked at 1/175.
- 2025, p. 44: the rises of the TEM are "assorbiti" only by an agreed clause.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, HIRED, month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_FROM = (
    date(2025, 7, 1),
    date(2025, 12, 1),
    date(2026, 7, 1),
    date(2027, 7, 1),
    date(2028, 6, 1),
)
_TEM = {
    "A1": ("3218.48", "3248.48", "3338.48", "3428.48", "3453.48"),
    "A2": ("2967.59", "2993.59", "3071.59", "3149.59", "3172.59"),
    "A3": ("2902.22", "2927.22", "3003.22", "3079.22", "3102.22"),
    "B1": ("2757.98", "2781.98", "2854.98", "2926.98", "2948.98"),
    "B2": ("2657.61", "2680.61", "2749.61", "2818.61", "2838.61"),
    "C1": ("2510.65", "2532.65", "2597.65", "2662.65", "2680.65"),
    "C2": ("2416.86", "2437.86", "2498.86", "2559.86", "2576.86"),
    "D1": ("2340.26", "2360.26", "2420.26", "2480.26", "2496.26"),
    "D2": ("2235.77", "2254.77", "2311.77", "2368.77", "2384.77"),
    "D3": ("2178.76", "2196.76", "2250.76", "2303.76", "2318.76"),
    "E1": ("2071.28", "2088.28", "2139.28", "2190.28", "2204.28"),
    "E2": ("1966.14", "1981.14", "2026.14", "2071.14", "2085.14"),
    "E3": ("1897.29", "1911.29", "1954.29", "1997.29", "2010.29"),
    "E4": ("1849.04", "1863.04", "1905.04", "1947.04", "1959.04"),
    "F": ("1767.46", "1781.46", "1821.46", "1861.46", "1873.46"),
}
_EDR = {
    "A1": 39,
    "A2": 34,
    "A3": 33,
    "B1": 32,
    "B2": 30,
    "C1": 28,
    "C2": 27,
    "D1": 26,
    "D2": 25,
    "D3": 24,
    "E1": 22,
    "E2": 20,
    "E3": 19,
    "E4": 19,
    "F": 18,
}


@pytest.mark.parametrize("level", list(_TEM))
def test_the_tem_of_each_step(level: str) -> None:
    """Minimo and IPO added, from July 2025 to June 2028."""
    periods = load_ccnl(CCNL).level_by_code(level).base_salary.periods

    assert {p.valid_from: p.value for p in periods if p.valid_from in _FROM} == dict(
        zip(_FROM, map(Decimal, _TEM[level]), strict=True)
    )


@pytest.mark.parametrize("level", ["A3", "C2", "D1", "F"])
def test_the_month_pays_the_table(level: str) -> None:
    """A June and a July of 2026 with a premio agreed; A3 has the EAR of 190."""
    extra = 190 if level == "A3" else 0
    before, after = (Decimal(_TEM[level][n]) for n in (1, 2))

    assert month(6, level).period_gross == before + extra
    assert month(7, level).period_gross == after + extra


def _in_2027(
    kind: str, number: int, level: str = "D1", events: tuple[AbsenceEvent, ...] = ()
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=getattr(PayrollRun, kind)(2027, number),
            payment_date=date(2027, number, 27),
            employment=Employment(
                ccnl_id=CCNL,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(HIRED),
                seniority=SeniorityFact.since(HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=True
            ),
            facts=PeriodFacts(events=events),
            opening_state=PeriodState.zero(),
        )
    )


def _amounts(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.parametrize("level", list(_EDR))
def test_the_edr_of_each_level(level: str) -> None:
    """September 2027, beside the EAR of the categories A and B."""
    ear = {"A": 190, "B": 100}.get(level[0], 0)
    paid = _amounts(_in_2027("regular", 9, level), "fixed_allowance_earning")

    assert sum(paid) == _EDR[level] + ear


def test_the_edr_is_in_the_thirteenth_and_out_of_the_tfr() -> None:
    """2,480.26 and 26.00; the quota 2,480.26 / 13.5 less 0.50% of 2,506.26."""
    result = _in_2027("thirteenth", 12)

    assert result.period_gross == Decimal("2506.26")
    assert _amounts(result, "tfr_accrual_item") == [Decimal("171.19")]


def test_the_edr_stops_in_a_month_without_pay() -> None:
    """A day off leaves it whole; a September away takes it too."""
    days = [
        AbsenceEvent(date(2027, 9, n), Decimal(8), no_pay_due=True)
        for n in range(1, 31)
        if date(2027, 9, n).weekday() < 5
    ]
    one = _amounts(_in_2027("regular", 9, events=(days[0],)), "absence_deduction")
    whole = _amounts(_in_2027("regular", 9, events=tuple(days)), "absence_deduction")

    assert one == [Decimal("113.38")]  # 2,480.26 x 8 / 175
    assert sum(whole) == Decimal("2506.26")


@pytest.mark.parametrize(("level", "ear"), [("A1", 190), ("B1", 100), ("C1", 0)])
def test_the_ear_by_category(level: str, ear: int) -> None:
    """In the month and in the thirteenth."""
    for result in (month(9, level), month(12, level, kind="thirteenth")):
        assert sum(_amounts(result, "fixed_allowance_earning")) == ear


@pytest.mark.parametrize(
    ("level", "amount"),
    [("A2", 41), ("B2", 37), ("C2", 33), ("D3", 31), ("E4", 26), ("F", 21)],
)
def test_the_elemento_perequativo(level: str, amount: int) -> None:
    """Only without a premio, and out of the TFR base."""
    without = month(9, level, employer={"second_level_premium": False})
    agreed = month(9, level)

    assert without.period_gross - agreed.period_gross == amount
    # Only the 0.50% of the worker's contribution changes.
    (quota,) = _amounts(without, "tfr_accrual_item")
    (plain,) = _amounts(agreed, "tfr_accrual_item")
    assert Decimal(0) <= plain - quota <= Decimal("0.21")


@pytest.mark.parametrize(
    ("elapsed", "pay"), [(2, "1856.87"), (8, "2053.03")], ids=["first", "second"]
)
def test_the_two_halves_of_an_apprenticeship(elapsed: int, pay: str) -> None:
    """Destination D1, twelve months, in September 2026."""
    contract = Apprentice(elapsed, programme_months=12)

    assert month(9, employment={"contract_type": contract}).period_gross == Decimal(pay)


def test_the_thirteenth_is_the_whole_monthly_pay() -> None:
    """2,420.26 and a superminimo of 150."""
    element = IndividualElement("superminimo", Decimal(150))
    result = month(
        12, kind="thirteenth", employment={"individual_elements": (element,)}
    )

    assert result.period_gross == Decimal("2570.26")


@pytest.mark.parametrize(
    ("day", "amount"), [(15, "1411.82"), (16, "1210.13")], ids=["16-days", "15-days"]
)
def test_the_twelfths_of_the_thirteenth(day: int, amount: str) -> None:
    """Hired on 15 or 16 June: 7 or 6 twelfths of 2,420.26."""
    result = month(12, kind="thirteenth", hired=date(2026, 6, day))

    assert result.period_gross == Decimal(amount)


@pytest.mark.parametrize(("hours", "amount"), [(8, "110.64"), (10, "138.30")])
def test_an_absence_is_deducted_by_its_hours(hours: int, amount: str) -> None:
    """2,420.26 / 175 for each hour of the schedule of the day."""
    absence = AbsenceEvent(date(2026, 9, 9), Decimal(hours), no_pay_due=False)

    assert _amounts(month(9, events=(absence,)), "absence_deduction") == [
        Decimal(amount)
    ]


@pytest.mark.parametrize(
    ("absorbable", "july"), [(False, "2520.26"), (True, "2460.26")]
)
def test_a_rise_is_absorbed_only_where_agreed(absorbable: bool, july: str) -> None:
    """The 60 EUR of July 2026 and a superminimo of 100: whole, or 40 left."""
    element = IndividualElement(
        "superminimo", Decimal(100), absorbable=absorbable, as_of=date(2026, 6, 1)
    )
    facts = {"individual_elements": (element,)}

    assert month(6, employment=facts).period_gross == Decimal("2460.26")
    assert month(7, employment=facts).period_gross == Decimal(july)
