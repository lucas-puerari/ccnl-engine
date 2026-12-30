"""One Edilizia ANCE operaio in two provinces: same national pay, own tables.

Operaio of level 2 hired on 1 March 2026, 168 ordinary hours and 21 days of
presence in March, no paid holiday.  The national part is the same in every
province: minimo 1,307.31 for 173 hours, 7.56 an hour, paid for 168
(1,270.08), contingenza 502.32, EDR 10.08.  The province adds its own
elements (amounts of the Cassa Edile tables in force from 1 March 2026):

- Milano (paghe dal 1 marzo 2026 p. 1): ITS 1.35 and EVR 0.29 an hour,
  mensa 10.00 and trasporto 4.82 a day of presence;
- Alessandria (tabelle operai dal 1 marzo 2026): ITS 1.35, mensa 0.45 and
  EVR 0.27 an hour.

The percentages of the CCNL (riposi annui 4.95%, Cassa Edile ferie and
gratifica 18.5%) apply to minimo, contingenza and ITS, and in Alessandria
to the mensa and the EDR as well, which its table puts in that base; the EVR
and the Milano mensa and trasporto are in none of them.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import Employment, PayrollEngine, PeriodResult
from italian_payroll_engine.inputs import (
    ContributableHours,
    ContributionHistory,
    EmploymentPeriod,
    EmploymentSector,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.results import BlockerCode
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    period,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_ENGINE = PayrollEngine.bundled()
_D = Decimal
_HOURS = _D(168)
_DAYS = 21
_RUN = "2026-03-regular"
_OPERAIO = Employment(
    ccnl_id="edilizia-ance",
    level_code="2",
    category=WorkerCategory.OPERAIO,
    seniority=new_hire(),
    employment_period=EmploymentPeriod(date(2026, 3, 1)),
    weekly_hours=WeeklyHours(_D(40)),
    full_time_weekly_hours=WeeklyHours(_D(40)),
    contribution_history=ContributionHistory(date(2005, 3, 1)),
    sector=EmploymentSector.PRIVATE,
    roles=frozenset(),
    tfr_treasury_fund=False,
    contract_type=Permanent(),
    pension_fund=NoPensionFund(),
)
_NATIONAL = {
    "base_salary": _D("1270.08"),
    "allowance_CONTINGENZA": _D("502.32"),
    "allowance_EDR": _D("10.08"),
}


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


def _march(province: str | None, *, railway: bool = False) -> PeriodResult:
    facts = replace(
        RESIDENT_ALGHERO,
        ordinary_hours_worked=ContributableHours(_HOURS),
        presence_days=_DAYS,
        paid_holiday_days=PaidHolidayDays(0),
        work_province=province,
    )
    worker = (
        replace(_OPERAIO, roles=frozenset({"armamento_ferroviario"}))
        if railway
        else _OPERAIO
    )
    return _ENGINE.calculate_period(period(worker, 3, facts=facts))


def _provincial(province: str) -> dict[str, Decimal]:
    if province == "IT-MI":
        return {
            "allowance_its": _cent(_D("1.35") * _HOURS),
            "allowance_evr": _cent(_D("0.29") * _HOURS),
            "allowance_mensa": _D("10.00") * _DAYS,
            "allowance_trasporto": _cent(_D("4.82") * _DAYS),
        }
    return {
        "allowance_its": _cent(_D("1.35") * _HOURS),
        "allowance_mensa": _cent(_D("0.45") * _HOURS),
        "allowance_evr": _cent(_D("0.27") * _HOURS),
    }


def _percentage_base(province: str) -> Decimal:
    own = _provincial(province)
    base = _NATIONAL["base_salary"] + _NATIONAL["allowance_CONTINGENZA"]
    base += own["allowance_its"]
    if province == "IT-AL":
        base += own["allowance_mensa"] + _NATIONAL["allowance_EDR"]
    return base


@pytest.mark.parametrize("province", ["IT-MI", "IT-AL"])
def test_the_national_part_is_the_same_in_both_provinces(province: str) -> None:
    """Minimo for 168 of 173 hours, contingenza and EDR do not move."""
    items = {
        i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in _march(province).pay_items
    }

    assert _cent(_D("1307.31") / 173) * _HOURS == _NATIONAL["base_salary"]
    assert {k: items[k] for k in _NATIONAL} == _NATIONAL


@pytest.mark.parametrize("province", ["IT-MI", "IT-AL"])
def test_each_province_pays_its_own_elements(province: str) -> None:
    """Milano adds trasporto and a daily mensa; Alessandria an hourly mensa."""
    items = {
        i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in _march(province).pay_items
    }
    own = _provincial(province)

    assert {k: items.get(k) for k in own} == own
    assert ("allowance_trasporto" in items) is (province == "IT-MI")


@pytest.mark.parametrize(
    ("province", "gross"), [("IT-MI", _D("2838.03")), ("IT-AL", _D("2619.14"))]
)
def test_the_gross_is_the_national_part_the_province_and_its_percentages(
    province: str, gross: Decimal
) -> None:
    """Milano: base 1,999.20, riposi 98.96, Cassa 369.85, gross 2,838.03.

    Alessandria: base 2,084.88 (the mensa and the EDR join it), riposi 103.20,
    Cassa 385.70, gross 2,619.14.
    """
    result = _march(province)
    items = {i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in result.pay_items}
    base = _percentage_base(province)
    riposi = _cent(base * _D("0.0495"))
    cassa = _cent(base * _D("0.185"))

    assert (items["riposi_annui"], items["cassa_edile"]) == (riposi, cassa)
    expected = sum(_NATIONAL.values(), _D(0)) + sum(
        _provincial(province).values(), _D(0)
    )
    assert expected + riposi + cassa == gross
    assert result.period_gross == gross
    assert result.blockers == ()


def test_alessandria_meals_enter_local_bases_but_not_railway_pay() -> None:
    """Railway: 168 x ((1,307.31 + 516.43)/173 + 1.35) x 15% = 299.67."""
    result = _march("IT-AL", railway=True)
    items = {i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in result.pay_items}

    assert items["cantiere_ferroviario"] == _D("299.67")
    assert items["riposi_annui"] == _D("103.20")
    assert items["cassa_edile"] == _D("385.70")
    assert items[f"cassa_edile_contributi_{_RUN}_emp"] == _cent(
        _D("12.41") * _HOURS * _D("0.0038")
    )


def test_the_two_provinces_differ_only_by_their_tables() -> None:
    """2,838.03 - 2,619.14 = 218.89: elements and percentages of each table."""
    milano, alessandria = _march("IT-MI"), _march("IT-AL")

    def own(province: str) -> Decimal:
        base = _percentage_base(province)
        return (
            sum(_provincial(province).values(), _D(0))
            + _cent(base * _D("0.0495"))
            + _cent(base * _D("0.185"))
        )

    assert milano.period_gross - alessandria.period_gross == own("IT-MI") - own("IT-AL")


def test_without_the_work_province_the_provincial_elements_block() -> None:
    """Only the national part is paid and a missing fact names the province."""
    result = _march(None)

    assert result.period_gross == (
        _NATIONAL["base_salary"]
        + _NATIONAL["allowance_CONTINGENZA"]
        + _NATIONAL["allowance_EDR"]
        + _cent(
            (_NATIONAL["base_salary"] + _NATIONAL["allowance_CONTINGENZA"])
            * _D("0.0495")
        )
        + _cent(
            (_NATIONAL["base_salary"] + _NATIONAL["allowance_CONTINGENZA"])
            * _D("0.185")
        )
    )
    assert (BlockerCode.MISSING_FACT, "territorial_supplement", "work_province") in {
        (b.code, b.feature, b.detail) for b in result.blockers
    }


def test_a_province_without_a_table_blocks() -> None:
    """Trapani has no table in the bundle: its elements and funds are left out."""
    result = _march("IT-TP")

    assert not result.is_payable
    assert ("territorial_table_missing", "territorial_supplement") in {
        (i.code, i.capability) for i in result.issues if i.blocks
    }
