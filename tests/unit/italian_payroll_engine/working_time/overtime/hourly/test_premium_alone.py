"""A band that pays the maggiorazione alone, on its own hourly base.

Commercio arts. 129 and 149: a quadro has "il 30%" alone for the overtime of a
Sunday, on the normale retribuzione.  Divisor 168: 1512 of base salary and 168
of seniority are 10.00 an hour; a superminimo of 168 makes the hour 11.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.hourly.rules import hourly_paid
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_COMMERCIO = load_ccnl("commercio-confcommercio")
_SUPERMINIMO = Allowance(
    code="superminimo",
    description="superminimo",
    monthly=TimeSeries(
        periods=(
            ValidityPeriod(valid_from=date.min, valid_until=None, value=Decimal(168)),
        )
    ),
    individual=True,
)


@pytest.mark.parametrize("superminimo", [False, True])
@pytest.mark.parametrize(
    ("level", "kind", "without", "with_it"),
    [
        ("Q", OvertimeKind.SUNDAY, "12.00", "12.00"),
        ("Q", OvertimeKind.WEEKDAY, "0.00", "0.00"),
        ("Q", OvertimeKind.HOLIDAY, "52.00", "56.00"),
        ("1", OvertimeKind.SUNDAY, "52.00", "56.00"),
    ],
)
def test_the_individual_pay_is_in_the_hour_and_not_in_the_premium(
    level: str, kind: OvertimeKind, without: str, with_it: str, *, superminimo: bool
) -> None:
    """Four hours: 4 x 30% x 10.00 = 12.00 alone, plus 4 x 11.00 with the hour."""
    chain = MonthlyPayChain(
        base=Decimal(1512),
        seniority=Decimal(168),
        allowances=((_SUPERMINIMO, Decimal(168)),) if superminimo else (),
    )
    event = OvertimeEvent(date(2026, 3, 8), Decimal(4), None, None, kind)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(_COMMERCIO, 2026, level))

    _, (decision,) = hourly_paid(
        event, rate, HourlyTerms(ccnl=_COMMERCIO, chain=chain, level_code=level)
    )

    assert decision.amount == Decimal(with_it if superminimo else without)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "paid"),
    [
        ("dmo-federdistribuzione", "IV", "12.00"),
        ("chimica-affini-pmi-unionchimica", "H", "12.67"),
    ],
)
def test_a_stated_share_of_the_hour_is_the_premium_alone(
    ccnl_id: str, level: str, paid: str
) -> None:
    """A multiplier of 0.30 stated for four hours, with the superminimo of 168.

    DMO leaves the superminimo out of the maggiorazione: 4 x 30% x 1680 / 168.
    Unionchimica art. 17 counts it, over 175 for a quadro too: 4 x 30% x 1848 / 175.
    """
    ccnl = load_ccnl(ccnl_id)
    chain = MonthlyPayChain(
        base=Decimal(1512),
        seniority=Decimal(168),
        allowances=((_SUPERMINIMO, Decimal(168)),),
    )
    event = OvertimeEvent(
        date(2026, 3, 8), Decimal(4), None, Decimal("0.30"), OvertimeKind.HOLIDAY
    )
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026, level))

    _, (decision,) = hourly_paid(
        event, rate, HourlyTerms(ccnl=ccnl, chain=chain, level_code=level)
    )

    assert decision.amount == Decimal(paid)


@pytest.mark.parametrize(
    ("day", "kind"),
    [(8, OvertimeKind.MULTIWEEK), (9, OvertimeKind.MULTIWEEK_SATURDAY)],
    ids=["friday", "saturday"],
)
def test_food_craft_flex_hours_only_pay_a_tabellare_premium(
    day: int, kind: OvertimeKind
) -> None:
    """Art. 25 (FLAI pp. 66-67): 8 x 10% x 1741.84 / 173 = 8.05.

    Returns:
        None.
    """  # noqa: DOC202
    ccnl, _ = with_subsector(
        load_ccnl("panificazione-artigianato-confartigianato"),
        "alimentazione",
        WorkerCategory.OPERAIO,
        level_code="4",
    )
    monthly, divisor = Decimal("1741.84"), Decimal(173)
    method = HourlyBaseMethod.MINIMO_TABELLARE
    base = HourlyBase(
        monthly / divisor, monthly, divisor, method, (("base_salary", monthly),)
    )
    event = OvertimeEvent(
        date(2026, 5, day), Decimal(8), hourly_rate=Decimal(12), kind=kind
    )
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026, "4"))
    with patch.object(HourlyTerms, "base", return_value=base) as get_base:
        paid, _ = hourly_paid(event, rate, HourlyTerms(ccnl=ccnl, level_code="4"))

    get_base.assert_called_once_with(
        event.event_date,
        "OvertimeEvent.hourly_rate",
        "overtime",
        method,
        supplement=True,
    )
    assert paid.multiplier is not None
    assert (event.hours * Decimal(12) * paid.multiplier).quantize(
        Decimal("0.01")
    ) == Decimal("8.05")


@pytest.mark.parametrize(
    ("excluded", "paid"),
    [(None, "56.00"), ((), "56.00"), (("seniority",), "50.80")],
    ids=["of_the_ccnl", "nothing", "seniority"],
)
def test_a_band_leaves_its_own_elements_out_of_the_hour_and_the_premium(
    excluded: tuple[str, ...] | None, paid: str
) -> None:
    """Without the seniority 4 x (1,680 / 168 + 30% x 1,512 / 168)."""
    chain = MonthlyPayChain(
        base=Decimal(1512),
        seniority=Decimal(168),
        allowances=((_SUPERMINIMO, Decimal(168)),),
    )
    event = OvertimeEvent(date(2026, 3, 8), Decimal(4), None, None, OvertimeKind.SUNDAY)
    bands = CCNLOvertimeBands.of(_COMMERCIO, 2026, "1")
    own = tuple(b.model_copy(update={"base_excluded": excluded}) for b in bands.bands)
    rate = resolve_overtime_rate(event, replace(bands, bands=own))

    _, (decision,) = hourly_paid(
        event, rate, HourlyTerms(ccnl=_COMMERCIO, chain=chain, level_code="1")
    )

    assert decision.amount == Decimal(paid)
