"""Overtime rates that rise within a day, read on the signed texts.

Each amount is the hourly base (monthly pay over 173, March 2026) times the
sum of the multipliers of the hours of 10 March 2026 (Saturday: the 7th):

- metalmeccanico-federmeccanica (2021, art. 7, PDF pp. 161-162), C3, 2158.26:
  "prime due ore 25%, ore successive 30%": 3 h x 3.80 = 47.41; turnisti at
  night "40%, 45%": 4.25 = 53.02; Saturday "50 per cento quando [...]
  superino le 2 ore": 2 x 1.25 + 1.50 = 4.00 = 49.90;
- metalmeccanica-cooperative (2025, art. 7, p. 100), C3, 2173.17, the same
  rates: 47.73, 53.39 and 50.25;
- metalmeccanico-confapi (2017, art. 29 g, p. 101), 5, 2206.20: 4.25 = 54.20;
- metalmeccanico-confimi-pmi (2021, art. 27 g, p. 135), 5, 2201.35: 54.08;
- metalmeccanico-artigianato (2021, art. 22, p. 84), 4, 1656.98: Saturday
  "25% per le prime 3 ore", then 50%: 5 h, 3.75 + 3.00 = 6.75 = 64.65;
- orafi-argentieri-industria-federorafi (2026, art. 5 ter, p. 19), 3, the
  minimum 1734.59 and a superminimo of 173.00, which the "paga base di fatto"
  holds: 3.80 = 41.90; at night 2 x 1.55 + 1.60 = 4.70 = 51.82; on Saturday
  40% "per tutte le ore": 4.20 = 46.31;
- concia-unic (2021, art. 35, p. 58), D1, 2175.99: night "1a ora 61%, ore
  successive 76%": 1.61 + 2 x 1.76 = 5.13 = 64.53; holiday 71%, 2 h: 43.02;
- radiotelevisive (2026, art. 42, p. 71), 5: occasional overtime "dopo la 1ª
  ora giornaliera" 34% for 33%: 4.01 on 2096.80 = 48.60 (televisivo) and on
  1984.75 = 46.00 (radiofonico).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import IndividualElement
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_DAY = OvertimeKind.WEEKDAY
_NIGHT = OvertimeKind.NIGHT
_SATURDAY = OvertimeKind.SATURDAY
_HOLIDAY = OvertimeKind.HOLIDAY
_REPAIR_EXCEPTED = {"metalmeccanico-federmeccanica", "metalmeccanica-cooperative"}


def _case(
    slug: str,
    level: str,
    kind: OvertimeKind,
    hours: int,
    amount: str,
    *,
    shift: bool | None = None,
) -> object:
    name = "shift-night" if shift else kind.value
    return pytest.param(
        slug,
        level,
        OvertimeEvent(
            date(2026, 3, 7 if kind is _SATURDAY else 10),
            Decimal(hours),
            kind=kind,
            in_periodic_shift=shift,
        ),
        amount,
        id=f"{slug}-{name}",
        marks=pytest.mark.census(slug),
    )


@pytest.mark.parametrize(
    ("slug", "level", "event", "amount"),
    [
        _case("metalmeccanico-federmeccanica", "C3", _DAY, 3, "47.41"),
        _case("metalmeccanico-federmeccanica", "C3", _NIGHT, 3, "53.02", shift=True),
        _case("metalmeccanico-federmeccanica", "C3", _SATURDAY, 3, "49.90"),
        _case("metalmeccanica-cooperative", "C3", _DAY, 3, "47.73"),
        _case("metalmeccanica-cooperative", "C3", _NIGHT, 3, "53.39", shift=True),
        _case("metalmeccanica-cooperative", "C3", _SATURDAY, 3, "50.25"),
        _case("metalmeccanico-confapi", "5", _NIGHT, 3, "54.20", shift=True),
        _case("metalmeccanico-confimi-pmi", "5", _NIGHT, 3, "54.08", shift=True),
        _case("metalmeccanico-artigianato", "4", _SATURDAY, 5, "64.65"),
        _case("orafi-argentieri-industria-federorafi", "3", _DAY, 3, "41.90"),
        _case("orafi-argentieri-industria-federorafi", "3", _NIGHT, 3, "51.82"),
        _case("orafi-argentieri-industria-federorafi", "3", _SATURDAY, 3, "46.31"),
        _case("concia-unic", "D1", _NIGHT, 3, "64.53"),
        _case("concia-unic", "D1", _HOLIDAY, 2, "43.02"),
        _case("radiotelevisive-televisivo", "5", _DAY, 3, "48.60"),
        _case("radiotelevisive-radiofonico", "5", _DAY, 3, "46.00"),
    ],
)
def test_the_hours_of_a_day_take_their_tier(
    slug: str, level: str, event: OvertimeEvent, amount: str
) -> None:
    """The run pays each hour at the rate its place in the day gives."""
    orafi = slug.startswith("orafi")
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id=slug,
            level_code=level,
            opening_state=PeriodState.zero(),
            individual_elements=(IndividualElement("superminimo", Decimal(173)),)
            if orafi
            else (),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (paid,) = [i.amount for i in result.pay_items if i.kind == "overtime_earning"]
    assert paid == Decimal(amount)
    # Radiotelevisive keeps the tier past 48 weekly hours, which need the week.
    codes = {i.code for i in result.issues}
    assert ("overtime_tier_not_applied" in codes) is slug.startswith("radiotelevisive")
    # Art. 7 leaves repair and maintenance out of the 50%: paid, with a notice.
    noticed = event.kind is _SATURDAY and slug in _REPAIR_EXCEPTED
    assert ("overtime_tier_exception_not_checked" in codes) is noticed
