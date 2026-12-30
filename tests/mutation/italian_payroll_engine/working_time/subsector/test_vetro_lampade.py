"""Vetro chapter XVII: the lampade e display have their own art. 19.

CNEL 135749 pp. 189-190 (the same in CNEL 192160 p. 188): "a) dalla 41ma
alla 48ma ora settimanale (su minimo tabellare e indennità contingenza) 20%
b) oltre la 48ma ora settimanale 26%", "2) lavoro straordinario notturno
(feriale) 50% 3) lavoro straordinario notturno (festivo) 65% 4) lavoro
notturno non compreso in turni avvicendati 38% 5) lavoro in giorni festivi
60%"; "la maggiore assorbe la minore".  The general art. 19 (p. 91: 18%,
22%, 30%, 50%, 55%, 65%) stays with Tabella A and the other sub-sectors.

LD_C, June 2026, 1.939,82 a month over 173: 11.2128 an hour.  Four
hours of weekday overtime of a new hire pay 4 x 11.2128 x 1.20 = 53.82.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.models import TimeSupplements

_VETRO = "vetro-meccanizzato-assovetro"
_DAY = date(2026, 6, 10)


def _supplements(subsector: str | None, level: str) -> TimeSupplements:
    ccnl, unknown = with_subsector(load_ccnl(_VETRO), subsector, None, level_code=level)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    return supplements


def _rates(bands: tuple[object, ...]) -> dict[str, Decimal]:
    return {b.code: b.rate.value_at(_DAY) for b in bands}  # type: ignore[attr-defined]


def test_lampade_take_the_bands_of_chapter_xvii() -> None:
    """20%, 26% past 48 hours in the week, 50%, 60% and 65%; base minimo."""
    own = _supplements("lampade_display", "LD_C")
    assert _rates(own.overtime_bands) == {
        "OT_41_48": Decimal("0.20"),
        "OT_OLTRE_48": Decimal("0.26"),
        "OT_NOTTURNO": Decimal("0.50"),
        "OT_FESTIVO": Decimal("0.60"),
        "OT_FESTIVO_NOTTURNO": Decimal("0.65"),
    }
    first, beyond, *_ = own.overtime_bands
    assert first.premium_base == "minimo_e_contingenza"
    assert (beyond.premium_base, beyond.hour_threshold_per_week) == (None, Decimal(48))
    assert own.hourly_base_method == "gross_incl_allowances"


def test_lampade_take_the_ordinary_hour_premiums() -> None:
    """60% on a festivo and the rest day, paid apart; 15%, 38%, 41,5%, 5%, 45%."""
    own = _supplements("lampade_display", "LD_A")
    assert _rates(own.supplement_bands) == {
        "U_HOLIDAY": Decimal("0.60"),
        "U_REST_DAY": Decimal("0.60"),
        "U_SUNDAY": Decimal("0.15"),
        "U_NIGHT": Decimal("0.38"),
        "U_NIGHT_SHIFT": Decimal("0.415"),
        "U_DAY_SHIFT": Decimal("0.05"),
        "U_NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST": Decimal("0.45"),
        "U_NIGHT_SHIFT_FIXED": Decimal("5.50"),
    }
    paid = {b.code: b.hours_paid_apart for b in own.supplement_bands}
    assert (paid["U_HOLIDAY"], paid["U_REST_DAY"], paid["U_SUNDAY"]) == (
        True,
        True,
        False,
    )


@pytest.mark.parametrize(
    ("subsector", "level"),
    [(None, "D"), ("soffio", "SO_3"), ("trasformazione", "TR_5")],
)
def test_the_other_sectors_keep_the_general_bands(
    subsector: str | None, level: str
) -> None:
    """18%, 22%, 30%; holiday work 55%."""
    general = _supplements(subsector, level)
    rates = _rates(general.overtime_bands)
    assert (rates["OT_41_48"], rates["OT_49"], rates["OT_OLTRE_49"]) == (
        Decimal("0.18"),
        Decimal("0.22"),
        Decimal("0.30"),
    )
    assert _rates(general.supplement_bands)["U_HOLIDAY_2"] == Decimal("0.55")


@pytest.mark.parametrize(
    ("kind", "multiplier"),
    [
        (OvertimeKind.WEEKDAY, "1.20"),
        (OvertimeKind.NIGHT, "1.50"),
        (OvertimeKind.HOLIDAY, "1.60"),
        (OvertimeKind.SUNDAY, "1.60"),
        (OvertimeKind.REST_DAY, "1.60"),
        (OvertimeKind.NIGHT_HOLIDAY, "1.65"),
        (OvertimeKind.NIGHT_SUNDAY, "1.65"),
    ],
)
def test_the_lampade_multiplier_of_each_kind(
    kind: OvertimeKind, multiplier: str
) -> None:
    """The first tier of each work kind."""
    bands = CCNLOvertimeBands(_supplements("lampade_display", "LD_C").overtime_bands)
    rate = resolve_overtime_rate(OvertimeEvent(_DAY, Decimal(2), kind=kind), bands)
    assert rate.multiplier == Decimal(multiplier)


def test_past_the_48th_hour_the_lampade_take_26_percent() -> None:
    """46 hours worked: two hours at 20%, two at 26%."""
    bands = CCNLOvertimeBands(_supplements("lampade_display", "LD_C").overtime_bands)
    event = OvertimeEvent(_DAY, Decimal(4), weekly_hours_before=Decimal(46))
    rate = resolve_overtime_rate(event, bands)
    assert rate.multiplier == Decimal("1.23")


def test_the_general_tiers_count_the_hours_of_the_week() -> None:
    """47 hours worked: the 48th hour at 18%, the 49th at 22%, the 50th at 30%."""
    bands = CCNLOvertimeBands(_supplements(None, "D").overtime_bands)
    event = OvertimeEvent(_DAY, Decimal(3), weekly_hours_before=Decimal(47))
    rate = resolve_overtime_rate(event, bands)
    assert rate.multiplier == (Decimal("1.18") + Decimal("1.22") + Decimal("1.30")) / 3


def _overtime_pay(seniority: SeniorityFact) -> Decimal:
    result = regular_period(
        employment=Employment(
            ccnl_id=_VETRO,
            level_code="LD_C",
            seniority=seniority,
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lampade_display"),
        current_year=employment_only(),
        events=(OvertimeEvent(_DAY, Decimal(4)),),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    return item.amount


def test_a_lampade_worker_is_paid_twenty_percent() -> None:
    """53.82 for four weekday hours of a new hire, not 18%."""
    assert _overtime_pay(new_hire()) == Decimal("53.82")


def test_the_twenty_percent_leaves_the_increments_out() -> None:
    """Two increments of LD_C: the hour on minimo and increments, the 20% on minimo."""
    two = SeniorityFact(
        months=60, as_of=date(2026, 1, 1), source=SenioritySource.EMPLOYER_RECORDS
    )
    ccnl = load_ccnl(_VETRO)
    increment = ccnl.parameters.seniority_increments.amount_by_level["LD_C"]
    amount = increment.value_at(_DAY)
    assert amount is not None
    minimo = Decimal("1939.82")
    hour = (minimo + 2 * amount) / 173
    premium = minimo / 173 * Decimal("0.20")
    expected = (4 * (hour + premium)).quantize(Decimal("0.01"))
    assert _overtime_pay(two) == expected
