"""The overtime bands of a role in place of the general ones of their kinds."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate
from italian_payroll_engine.working_time.overtime.role.rules import with_role_overtime

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.models import OvertimeBand, TimeSupplements


def _ccnl() -> CCNL:
    return load_ccnl("chimica-farmaceutica-federchimica")


def _supplements(ccnl: CCNL) -> TimeSupplements:
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    return ccnl.work_rules.time_supplements


def _weekday(ccnl: CCNL) -> list[OvertimeBand]:
    bands = _supplements(ccnl).overtime_bands
    return [b for b in bands if "weekday" in b.applies_to_kinds]


def _abrasivi() -> CCNL:
    ccnl = _ccnl()
    rules = ccnl.work_rules
    assert rules is not None
    own = rules.subsector_rules["abrasivi"].time_supplements
    work = rules.model_copy(update={"time_supplements": own})
    return ccnl.model_copy(update={"work_rules": work})


@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_the_bands_of_a_held_role_replace_those_of_their_kinds() -> None:
    """The weekday of the discontinui; the night and the others stay."""
    before = _ccnl()
    after = with_role_overtime(before, {"discontinuo", "another"}, None)
    codes = [b.code for b in _supplements(after).overtime_bands]

    assert [b.code for b in _weekday(after)] == [
        "OT_DISCONTINUI",
        "OT_DISCONTINUI_48",
        "OT_DISCONTINUI_60",
        "OT_DISCONTINUI_GIORNO",
    ]
    assert {b.role for b in _weekday(after)} == {None}
    assert "OT_NOTTURNO" in codes
    assert "OT_DIURNO" not in codes


@pytest.mark.parametrize("roles", [frozenset(), frozenset({"guardiano"})])
def test_who_holds_no_such_role_keeps_the_ccnl(roles: frozenset[str]) -> None:
    """No copy without a table."""
    ccnl = _ccnl()

    assert with_role_overtime(ccnl, roles, WorkerCategory.OPERAIO) is ccnl


def test_a_ccnl_without_rules_stays() -> None:
    """Neither work rules nor supplements."""
    none = _ccnl().model_copy(update={"work_rules": None})
    rules = _ccnl().work_rules
    assert rules is not None
    empty = rules.model_copy(update={"time_supplements": None})
    without = _ccnl().model_copy(update={"work_rules": empty})

    assert with_role_overtime(none, {"discontinuo"}, None) is none
    assert with_role_overtime(without, {"discontinuo"}, None) is without


@pytest.mark.parametrize(
    ("category", "last"),
    [
        (WorkerCategory.OPERAIO, "OT_ABR_PLURI_48"),
        (WorkerCategory.IMPIEGATO, "OT_ABR_PLURI_44"),
        (None, "OT_ABR_PLURI_40"),
    ],
)
def test_a_band_of_a_category_is_of_its_workers(
    category: WorkerCategory | None, last: str
) -> None:
    """Abrasivi: 30% past 48 hours for the operai, 44 for the impiegati."""
    after = with_role_overtime(_abrasivi(), {"orario_pluriperiodale"}, category)

    assert _weekday(after)[-1].code == last


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("stated", "multiplier"),
    [(None, "1.175"), ("4", "1.30"), ("8", "1.35")],
)
def test_a_band_may_count_the_overtime_of_the_week(
    stated: str | None, multiplier: str
) -> None:
    """Eight hours of the continuous cycle, whatever the hours worked before."""
    ccnl = with_role_overtime(_ccnl(), {"turno_3x7"}, None)
    event = OvertimeEvent(
        date(2026, 9, 10),
        Decimal(8),
        weekly_hours_before=Decimal(40),
        weekly_supplementary_hours_before=None if stated is None else Decimal(stated),
    )
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026, "D1"))

    assert rate.multiplier == Decimal(multiplier)
    assert rate.tiers == ()
